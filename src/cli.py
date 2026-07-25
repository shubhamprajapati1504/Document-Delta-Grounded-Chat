from __future__ import annotations
import argparse,json
from pathlib import Path
from src.ingest.base import Ingestor
from src.ingest.pdf_native import NativePdfAdapter
from src.ingest.pdf_scanned import ScannedPdfAdapter
from src.ingest.dwg import DwgAdapter
from src.delta.engine import compute_delta
from src.delta.report import write_report
from src.markup.render import render_markup
from src.chat.index import Index
from src.chat.answer import answer
from src.chat.llm import gemini_from_env
from src.config import settings
from src.observability.tracing import Trace

def documents(base,revised,scan=False):
    adapters=[ScannedPdfAdapter()] if scan else [NativePdfAdapter()]
    adapters += [DwgAdapter()]
    ingestor=Ingestor(adapters)
    return ingestor.ingest('base',base),ingestor.ingest('revised',revised)

def compare(args):
    trace=Trace(args.out)
    try:
        with trace.stage('ingest',base=args.base,revised=args.revised,ocr=args.scanned): base,revised=documents(args.base,args.revised,args.scanned)
        with trace.stage('delta'): changes=compute_delta(base,revised,settings.similarity_threshold); trace.telemetry['delta_counts']={x:sum(c.change_type==x for c in changes) for x in ('added','removed','modified','moved')}
        with trace.stage('report'): write_report(changes,args.out,base.pid,revised.pid)
        with trace.stage('markup'): render_markup(args.revised,changes,str(Path(args.out)/'revised_markup.pdf'))
        print(json.dumps({'request_id':trace.request_id,'changes':len(changes),'report':str(Path(args.out)/'delta_report.md')},indent=2))
    finally: trace.save()

def chat(args):
    trace=Trace(args.out)
    try:
        with trace.stage('ingest'): base,revised=documents(args.base,args.revised,args.scanned)
        with trace.stage('delta'): changes=compute_delta(base,revised,settings.similarity_threshold)
        index=Index(base,revised,changes); print('Grounded chat. Type exit to quit.')
        llm=gemini_from_env() if args.llm else None
        if args.llm and not llm: raise RuntimeError('Set GEMINI_API_KEY before using --llm. The default chat is free and extractive.')
        while True:
            question=input('> ').strip()
            if question.lower() in {'exit','quit'}: break
            with trace.stage('retrieval_and_answer',question=question,llm=bool(llm)):
                result=answer(index,question,llm); trace.telemetry['retrieval_hits']=result['retrieval_hits']
                if result.get('llm'):
                    call=result['llm']; trace.telemetry['llm_calls']=trace.telemetry.get('llm_calls',[])+[{'model':call.model,'input_tokens':call.input_tokens,'output_tokens':call.output_tokens,'estimated_cost_usd':call.estimated_cost_usd}]
                if result.get('llm_error'): trace.telemetry['llm_error']=result['llm_error']
            print(result['answer'])
    finally: trace.save()

def main():
    parser=argparse.ArgumentParser(); sub=parser.add_subparsers(required=True)
    for name,fn in [('compare',compare),('chat',chat)]:
        p=sub.add_parser(name); p.add_argument('--base',required=True);p.add_argument('--revised',required=True);p.add_argument('--out',required=True);p.add_argument('--scanned',action='store_true');p.set_defaults(fn=fn)
        if name=='chat': p.add_argument('--llm',action='store_true',help='Use Gemini only when GEMINI_API_KEY is configured.')
    args=parser.parse_args(); args.fn(args)
if __name__=='__main__': main()
