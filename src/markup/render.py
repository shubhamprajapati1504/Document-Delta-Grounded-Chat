from pathlib import Path
import fitz
from src.delta.engine import Delta

def render_markup(revised_pdf:str, changes:list[Delta], destination:str):
    doc=fitz.open(revised_pdf)
    colors={'added':(0,0.75,0),'modified':(1,0.55,0),'removed':(0.9,0,0)}
    for change in changes:
        if change.change_type=='removed' or change.page>len(doc): continue
        rect=fitz.Rect(change.bbox); page=doc[change.page-1]; annot=page.add_rect_annot(rect); annot.set_colors(stroke=colors[change.change_type]); annot.set_info(title=change.id,content=change.description); annot.update()
    Path(destination).parent.mkdir(parents=True,exist_ok=True); doc.save(destination);doc.close()
