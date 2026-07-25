from __future__ import annotations
from pathlib import Path
import re
import fitz
from src.canonical.model import CanonicalDocument, CanonicalItem
from src.ingest.base import FormatAdapter

def classify(text: str) -> str:
    if re.search(r'\b\d+(?:\.\d+)?\s*(?:mm|in|bar|psi|m)\b', text, re.I): return 'dimension'
    if re.search(r'\b(?:note|spec|warning)\b', text, re.I): return 'note'
    return 'text'

class NativePdfAdapter(FormatAdapter):
    def supports(self, path: Path) -> bool: return path.suffix.lower() == '.pdf'
    def ingest(self, pid: str, path: Path) -> CanonicalDocument:
        doc = fitz.open(path); items=[]
        for page_no, page in enumerate(doc, 1):
            blocks = page.get_text('blocks', sort=True)
            for index, block in enumerate(blocks):
                text = ' '.join(block[4].split())
                if text:
                    items.append(CanonicalItem(f'{pid}-p{page_no}-i{index}', classify(text), text, page_no, tuple(round(x, 1) for x in block[:4]), 'native_text'))
        result = CanonicalDocument(pid, str(path), 'native_pdf', len(doc), items, {'extractor': 'PyMuPDF'})
        doc.close(); return result
