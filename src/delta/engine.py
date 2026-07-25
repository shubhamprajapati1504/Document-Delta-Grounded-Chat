from __future__ import annotations
from dataclasses import dataclass, asdict
from difflib import SequenceMatcher
import re
from src.canonical.model import CanonicalDocument, CanonicalItem

def norm(value: str) -> str: return re.sub(r'\W+', ' ', value.lower()).strip()
def similarity(a: str,b: str) -> float: return SequenceMatcher(None,norm(a),norm(b)).ratio()

@dataclass
class Delta:
    id: str; change_type: str; item_type: str; page: int; bbox: tuple[float,float,float,float]
    description: str; confidence: float; confidence_reason: str; base_item_id: str|None; revised_item_id: str|None
    old_text: str|None; new_text: str|None
    def to_dict(self): return asdict(self)

def compute_delta(base: CanonicalDocument, revised: CanonicalDocument, threshold: float=.55) -> list[Delta]:
    """Stable two-pass matching: exact normalized line, then best same-page fuzzy line."""
    unused_b={x.id:x for x in base.items}; unused_r={x.id:x for x in revised.items}; matches=[]
    by_text={}
    for item in base.items: by_text.setdefault(norm(item.text), []).append(item)
    for item in revised.items:
        options=[x for x in by_text.get(norm(item.text),[]) if x.id in unused_b]
        if options:
            candidate=min(options,key=lambda x:abs(x.page-item.page)); matches.append((candidate,item,1.0)); unused_b.pop(candidate.id);unused_r.pop(item.id)
    for r in list(unused_r.values()):
        candidates=[b for b in unused_b.values() if b.page==r.page and b.kind==r.kind]
        if candidates:
            b,score=max(((b,similarity(b.text,r.text)) for b in candidates),key=lambda z:z[1])
            if score>=threshold: matches.append((b,r,score)); unused_b.pop(b.id);unused_r.pop(r.id)
    changes=[]; index=1
    def add(kind,item,desc,conf,reason,base_id=None,revised_id=None,old_text=None,new_text=None):
        nonlocal index
        changes.append(Delta(f'delta-{index:03d}',kind,item.kind,item.page,item.bbox,desc,round(conf,2),reason,base_id,revised_id,old_text,new_text)); index+=1
    for b,r,score in matches:
        if norm(b.text)!=norm(r.text): add('modified',r,f'Changed “{b.text}” to “{r.text}”.',score,f'fuzzy same-page match ({score:.2f})',b.id,r.id,b.text,r.text)
        elif b.page != r.page or abs(b.bbox[0]-r.bbox[0]) > 80 or abs(b.bbox[1]-r.bbox[1]) > 80:
            add('moved',r,f'Moved “{r.text}” from page {b.page} to page {r.page}.',.98,'exact normalized text with changed location',b.id,r.id,b.text,r.text)
    for b in unused_b.values(): add('removed',b,f'Removed “{b.text}”.',.94,'unmatched after exact and fuzzy alignment',b.id,None,b.text,None)
    for r in unused_r.values(): add('added',r,f'Added “{r.text}”.',.94,'unmatched after exact and fuzzy alignment',None,r.id,None,r.text)
    return changes
