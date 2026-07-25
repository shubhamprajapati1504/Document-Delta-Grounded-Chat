from pathlib import Path
import json
from src.cli import documents
from src.delta.engine import compute_delta
from src.chat.index import Index
from src.chat.answer import answer

def main():
    labels=json.loads(Path('eval/datasets/labels.json').read_text()); base,revised=documents('data/samples/native/rev-a.pdf','data/samples/native/rev-b.pdf')
    changes=compute_delta(base,revised); actual=[x.change_type for x in changes]; expected=labels['expected_change_types']
    # Label granularity: compare typed event multiset; duplicates are counted independently.
    tp=sum(min(actual.count(k),expected.count(k)) for k in set(expected)); precision=tp/len(actual) if actual else 0; recall=tp/len(expected) if expected else 0; f1=2*precision*recall/(precision+recall) if precision+recall else 0
    idx=Index(base,revised,changes); answers=[answer(idx,q['question']) for q in labels['qa']]
    correctness=sum(q['must_contain'].lower() in a['answer'].lower() for q,a in zip(labels['qa'],answers))/len(answers)
    citation=sum(any(c.startswith(q['required_citation_prefix']) for c in a['citations']) for q,a in zip(labels['qa'],answers))/len(answers)
    moved_base,moved_revised=documents('data/samples/moved/rev-a.pdf','data/samples/moved/rev-b.pdf')
    moved=compute_delta(moved_base,moved_revised)
    move_recall=1.0 if any(x.change_type=='moved' and 'P-201' in (x.new_text or '') for x in moved) else 0.0
    print(json.dumps({'delta':{'precision':round(precision,3),'recall':round(recall,3),'f1':round(f1,3),'detected':len(actual),'move_recall':move_recall},'chat':{'correctness':correctness,'citation_accuracy':citation},'known_failure':labels['known_failure']},indent=2))
if __name__=='__main__':main()
