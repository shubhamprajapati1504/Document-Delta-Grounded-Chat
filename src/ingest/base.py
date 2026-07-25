from __future__ import annotations
from abc import ABC, abstractmethod
from pathlib import Path
from src.canonical.model import CanonicalDocument

class FormatAdapter(ABC):
    @abstractmethod
    def supports(self, path: Path) -> bool: ...
    @abstractmethod
    def ingest(self, pid: str, path: Path) -> CanonicalDocument: ...

class Ingestor:
    def __init__(self, adapters: list[FormatAdapter]): self.adapters = adapters
    def ingest(self, pid: str, path: str) -> CanonicalDocument:
        target = Path(path)
        if not target.exists(): raise FileNotFoundError(f'PID {pid} cannot resolve {target}')
        for adapter in self.adapters:
            if adapter.supports(target): return adapter.ingest(pid, target)
        raise ValueError(f'No format adapter for {target.suffix}')
