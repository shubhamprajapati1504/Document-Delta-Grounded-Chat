from pathlib import Path
from src.ingest.base import FormatAdapter

class DwgAdapter(FormatAdapter):
    def supports(self, path: Path) -> bool: return path.suffix.lower() == '.dwg'
    def ingest(self, pid, path):
        raise RuntimeError('DWG adapter seam is registered. Configure an ODA/DWG-to-DXF converter before ingesting DWG.')
