from __future__ import annotations
from collections import Counter, defaultdict
from pathlib import Path
import json
from src.delta.engine import Delta

def write_report(changes:list[Delta], out:str, base_pid:str, revised_pid:str)->None:
    destination=Path(out); destination.mkdir(parents=True,exist_ok=True)
    payload={'base_pid':base_pid,'revised_pid':revised_pid,'summary':dict(Counter(x.change_type for x in changes)),'changes':[x.to_dict() for x in changes]}
    (destination/'delta.json').write_text(json.dumps(payload,indent=2),encoding='utf-8')
    grouped=defaultdict(list)
    for change in changes: grouped[change.page].append(change)
    lines=['# Delta report','',f'**Base:** `{base_pid}`  ',f'**Revised:** `{revised_pid}`','', '## Summary']
    lines += [f'- {kind}: {count}' for kind,count in sorted(payload['summary'].items())]
    for page,items in sorted(grouped.items()):
        lines += ['',f'## Page {page}']
        lines += [f'- **{x.id} · {x.change_type} · {x.item_type}** (confidence {x.confidence:.0%}): {x.description}  \n  Location: `{x.bbox}` · Reason: {x.confidence_reason}' for x in items]
    (destination/'delta_report.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
