from __future__ import annotations
from contextlib import contextmanager
from dataclasses import dataclass,field,asdict
from pathlib import Path
from time import perf_counter
from uuid import uuid4
import json, logging

@dataclass
class Trace:
    out:str; request_id:str=field(default_factory=lambda:uuid4().hex); stages:list=field(default_factory=list); telemetry:dict=field(default_factory=dict); errors:list=field(default_factory=list)
    @contextmanager
    def stage(self,name,**metadata):
        started=perf_counter()
        try: yield
        except Exception as exc: self.errors.append({'stage':name,'type':type(exc).__name__,'message':str(exc)}); raise
        finally: self.stages.append({'name':name,'duration_ms':round((perf_counter()-started)*1000,2),**metadata})
    def save(self):
        root=Path(self.out); (root/'traces').mkdir(parents=True,exist_ok=True); (root/'logs').mkdir(parents=True,exist_ok=True)
        data=asdict(self); (root/'traces'/f'{self.request_id}.json').write_text(json.dumps(data,indent=2),encoding='utf-8')
        with (root/'logs'/'events.jsonl').open('a',encoding='utf-8') as f: f.write(json.dumps({'request_id':self.request_id,'stages':self.stages,'errors':self.errors})+'\n')
