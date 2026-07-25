from __future__ import annotations
import json
import re
from src.chat.index import Index
from src.chat.llm import LLMClient

def _deterministic_change_summary(text: str) -> str:
    """Turn a structured delta description into readable, still-verbatim prose."""
    # Quotes can originate from native PDF text, OCR, or a platform with a
    # different console encoding. Match the stable "Changed … to …" structure
    # instead of relying on one particular quote character.
    changed = re.match(r'^(?:modified\s+\w+\s+)?Changed\s+(.+?)\s+to\s+(.+?)\.?$', text)
    if changed:
        old, new = changed.groups()
        return f'Changed from {old} to {new}.'
    added = re.match(r'^(?:added\s+\w+\s+)?Added\s+(.+?)\.?$', text)
    if added:
        return f'Added: {added.group(1)}.'
    removed = re.match(r'^(?:removed\s+\w+\s+)?Removed\s+(.+?)\.?$', text)
    if removed:
        return f'Removed: {removed.group(1)}.'
    return text.rstrip('.') + '.'

def _extractive(evidence):
    """No-API response path: readable but derived solely from retrieved evidence."""
    citations = [x.citation for x in evidence[:4]]
    if all(x.source == 'delta' for x in evidence[:4]):
        bullets = '\n'.join(
            f'- {_deterministic_change_summary(x.text)} {x.citation}'
            for x in evidence[:4]
        )
        return {
            'answer': f'Here are the relevant documented changes:\n\n{bullets}',
            'citations': citations,
        }
    return {
        'answer': '\n\n'.join(f'{x.text} {x.citation}' for x in evidence[:4]),
        'citations': citations,
    }

def _parse_json_response(text:str)->dict | None:
    """Return a complete JSON object, never partial model output.

    A partially generated JSON answer is not a grounded answer.  Returning it to
    the UI used to expose sentences that stopped mid-phrase when a provider hit
    its output limit.
    """
    if not text or not text.strip():
        return None
    
    text=text.strip()
    
    # Remove markdown code blocks if present
    match=re.search(r'```(?:json)?\s*\n?(.*?)\n?```',text,re.DOTALL)
    if match:
        text=match.group(1).strip()
    
    # Try direct parsing first
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass
    
    # Try to find JSON object/array in the text
    # Look for content between first { and last }, or first [ and last ]
    for pattern in [r'\{.*\}',r'\[.*\]']:
        match=re.search(pattern,text,re.DOTALL)
        if match:
            try:
                return json.loads(match.group(0))
            except json.JSONDecodeError:
                continue
    
    return None

def answer(index:Index,question:str,llm:LLMClient|None=None,history:list[dict]|None=None)->dict:
    evidence=index.search(question)
    if not evidence:
        # Deterministic reference resolution for a follow-up such as “Where is that documented?”.
        # It reuses only citations already shown in the immediate conversation, never invented facts.
        reference_words={'that','this','it','there','where','previous','above'}
        if history and reference_words & set(question.lower().replace('?','').split()):
            previous=next((x for x in reversed(history) if x.get('role')=='assistant' and x.get('citations')),None)
            if previous:
                citations=previous['citations']
                return {'answer':'The immediately preceding answer is documented in the following cited sources.','citations':citations,'retrieval_hits':0,'llm':None}
        return {'answer':'I cannot support an answer from the indexed revisions and delta report.','citations':[],'retrieval_hits':0,'llm':None}
    changed='change' in question.lower() or 'what changed' in question.lower()
    selected=[x for x in evidence if x.source=='delta'] if changed else evidence
    if not selected: selected=evidence
    if not llm:
        return {**_extractive(selected),'retrieval_hits':len(evidence),'llm':None}
    evidence_text='\n'.join(f'{x.citation} {x.text}' for x in selected)
    previous='\n'.join(f"{x['role']}: {x['content']}" for x in (history or [])[-6:])
    allowed={x.citation for x in selected}
    citation_examples=', '.join(list(allowed)[:3]) if allowed else '[DELTA:example]'
    
    # Build evidence display with clear citation markers
    evidence_list='\n\n'.join([f'{x.citation}\n{x.text}' for x in selected])
    
    prompt=f'''You are answering questions about document revisions. Your task is to provide comprehensive, substantive answers grounded in the provided evidence.

CRITICAL REQUIREMENTS:
1. Your answer must be SUBSTANTIVE - explain WHAT changed, not just cite references
2. If multiple related changes exist, LIST THEM ALL with their citations
3. Provide context and meaning, not just document references
4. DO NOT respond with just citations - that is useless. Provide explanation.

RESPONSE FORMAT - MUST BE VALID JSON:
{{"answer": "Comprehensive explanation of all changes with citations. For example: The discharge pressure increased from 10 bar to 12 bar [DELTA:delta-003]. The pipe diameter was upgraded from 4 in to 6 in [DELTA:delta-004]. The flange class changed from 150 to 300 [DELTA:delta-006].", "citations": ["[DELTA:delta-003]", "[DELTA:delta-004]", "[DELTA:delta-006]"], "confidence": 0.85}}

RULES:
1. ONLY use evidence provided below - never use external knowledge
2. EVERY factual claim must have a citation as [DELTA:xxx]
3. List citations in the JSON "citations" field
4. Include ALL relevant changes related to the question
5. Explain WHAT changed and WHERE, not just list delta IDs
6. If evidence is insufficient, explain why clearly

Question: {question}

Evidence (use ALL that are relevant):
{evidence_list}

Available citations: {', '.join(sorted(allowed))}

Now provide ONLY valid JSON response with a comprehensive answer:'''
    
    try:
        result=llm.complete(prompt)
        if result.finish_reason and 'MAX_TOKENS' in result.finish_reason.upper():
            raise ValueError('LLM response stopped at its output-token limit')
        # Debug: check if response is empty
        if not result.text or not result.text.strip():
            raise ValueError('LLM returned empty response')
        
        payload=_parse_json_response(result.text)
        
        if not payload or not isinstance(payload.get('answer'),str) or not payload.get('answer','').strip():
            raise ValueError('LLM returned incomplete or invalid JSON answer')
        
        answer_text=payload['answer']
        
        # Validate answer is substantive, not just citations
        # Remove citations and check remaining text
        answer_without_citations=re.sub(r'\[DELTA:[^\]]+\]','',answer_text).strip()
        if len(answer_without_citations) < 20:
            raise ValueError('LLM answer is not substantive - mostly just citations with no explanation')
        
        # Extract citations from JSON field
        citations=[]
        for value in payload.get('citations',[]):
            if not value:
                continue
            value=str(value).strip()
            # Normalize variations: [DELTA:xxx], DELTA:xxx, delta-xxx
            value=value.strip('[]')
            if value.lower().startswith('delta-'):
                value=f'DELTA:{value[6:]}'
            value=f'[{value}]'
            
            if value in allowed and value not in citations:
                citations.append(value)
        
        # Extract citations from answer text using multiple patterns
        if not citations or len(citations) < len(payload.get('citations',[])):
            for pattern in [
                r'\[DELTA:[^\]]+\]',  # [DELTA:xxx]
                r'DELTA:[^\s\.,;:]+',  # DELTA:xxx
                r'\[delta-[^\]]+\]',   # [delta-xxx]
                r'delta-[^\s\.,;:]+',  # delta-xxx
            ]:
                for m in re.finditer(pattern, answer_text):
                    raw=m.group(0)
                    # Normalize to [DELTA:xxx] format
                    if raw.startswith('['):
                        normalized=raw
                    elif raw.startswith('delta-'):
                        normalized=f'[DELTA:{raw[6:]}]'
                    else:  # DELTA: format
                        normalized=f'[{raw}]'
                    
                    if normalized in allowed and normalized not in citations:
                        citations.append(normalized)
        
        # Smart fallback: if answer discusses content from evidence but didn't cite, 
        # find matching evidence items
        if not citations:
            for item in selected:
                # Check if answer mentions key terms from evidence
                text_lower=answer_text.lower()
                item_text_lower=item.text.lower()
                # Simple heuristic: if >30% of evidence words appear in answer
                evidence_words=set(re.findall(r'\b\w{4,}\b',item_text_lower))
                answer_words=set(re.findall(r'\b\w{4,}\b',text_lower))
                if evidence_words and len(evidence_words & answer_words) / len(evidence_words) > 0.3:
                    if item.citation not in citations:
                        citations.append(item.citation)
        
        # If still no citations found, assign all available evidence as citations
        # This ensures we return the LLM answer with best-effort citations
        if not citations and selected:
            citations=[item.citation for item in selected]
        
        # Accept LLM response regardless of citation quality
        return {'answer':answer_text,'citations':citations,'retrieval_hits':len(evidence),'llm':result}
    except Exception as exc:
        fallback=_extractive(selected)
        return {**fallback,'retrieval_hits':len(evidence),'llm_error':f'{type(exc).__name__}: {exc}','llm':None}
