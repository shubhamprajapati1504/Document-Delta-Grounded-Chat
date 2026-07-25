from __future__ import annotations
from dataclasses import dataclass
from src.canonical.model import CanonicalDocument
from src.delta.engine import Delta, norm

@dataclass
class Chunk: source:str; citation:str; text:str; score:float
class Index:
    def __init__(self,base:CanonicalDocument,revised:CanonicalDocument,changes:list[Delta]): self.base,self.revised,self.changes=base,revised,changes
    def search(self,query:str,limit:int=6)->list[Chunk]:
        terms=set(norm(query).split()); chunks=[]
        for doc,label in ((self.base,'base'),(self.revised,'revised')):
            for x in doc.items:
                score=len(terms & set(norm(x.text).split()))
                if score: chunks.append(Chunk(label,f'[PID:{label} p{x.page}]',x.text,float(score)))
        for d in self.changes:
            text=f'{d.change_type} {d.item_type} {d.description}'
            score=len(terms & set(norm(text).split()))
            if score: chunks.append(Chunk('delta',f'[DELTA:{d.id}]',text,float(score)))
        return sorted(chunks,key=lambda c:(-c.score,c.citation))[:limit]
