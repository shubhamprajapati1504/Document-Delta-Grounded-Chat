from __future__ import annotations
from dataclasses import dataclass, asdict
from typing import Literal

BBox = tuple[float, float, float, float]

@dataclass(frozen=True)
class CanonicalItem:
    id: str
    kind: Literal['text', 'dimension', 'note', 'geometry', 'table_cell']
    text: str
    page: int
    bbox: BBox
    source: str

@dataclass
class CanonicalDocument:
    pid: str
    path: str
    format: str
    pages: int
    items: list[CanonicalItem]
    metadata: dict
    def to_dict(self): return {**asdict(self), 'items': [asdict(x) for x in self.items]}
