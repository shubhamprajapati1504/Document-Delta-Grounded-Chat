from __future__ import annotations
from pathlib import Path
import fitz, pytesseract
from PIL import Image
from src.canonical.model import CanonicalDocument, CanonicalItem
from src.ingest.base import FormatAdapter
from src.ingest.pdf_native import classify

class ScannedPdfAdapter(FormatAdapter):
    """Explicitly selected for scanned PDFs; OCR preserves word-line locations."""
    def supports(self, path: Path) -> bool: return path.suffix.lower() == '.pdf'
    def ingest(self, pid: str, path: Path) -> CanonicalDocument:
        doc=fitz.open(path); items=[]
        for page_no, page in enumerate(doc, 1):
            pix=page.get_pixmap(matrix=fitz.Matrix(2,2), alpha=False)
            image=Image.frombytes('RGB',[pix.width,pix.height],pix.samples)
            data=pytesseract.image_to_data(image, output_type=pytesseract.Output.DICT)
            # OCR emits words. Reassemble layout lines so the delta engine can
            # align meaningful drawing notes/dimensions rather than individual tokens.
            lines = {}
            for i, word in enumerate(data['text']):
                word = ' '.join(word.split())
                if not word: continue
                key = (data['block_num'][i], data['par_num'][i], data['line_num'][i])
                x,y,w,h=(data[k][i]/2 for k in ('left','top','width','height'))
                lines.setdefault(key, []).append((word, x, y, x+w, y+h))
            for line_no, words in enumerate(lines.values()):
                words.sort(key=lambda entry: entry[1]); text=' '.join(entry[0] for entry in words)
                bbox=(min(x[1] for x in words), min(x[2] for x in words), max(x[3] for x in words), max(x[4] for x in words))
                items.append(CanonicalItem(f'{pid}-p{page_no}-ocr{line_no}', classify(text), text, page_no, bbox, 'ocr'))
        output=CanonicalDocument(pid,str(path),'scanned_pdf',len(doc),items,{'extractor':'tesseract'})
        doc.close(); return output
