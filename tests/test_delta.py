import unittest
from src.canonical.model import CanonicalDocument,CanonicalItem
from src.delta.engine import compute_delta

class DeltaTests(unittest.TestCase):
 def test_modified_line_is_not_two_events(self):
  b=CanonicalDocument('a','a','x',1,[CanonicalItem('a','dimension','Pressure 10 bar',1,(0,0,1,1),'x')],{})
  r=CanonicalDocument('b','b','x',1,[CanonicalItem('b','dimension','Pressure 12 bar',1,(0,0,1,1),'x')],{})
  result=compute_delta(b,r)
  self.assertEqual(['modified'],[x.change_type for x in result])
 def test_exact_text_on_new_page_is_move(self):
  b=CanonicalDocument('a','a','x',1,[CanonicalItem('a','text','Valve V-9',1,(0,0,1,1),'x')],{})
  r=CanonicalDocument('b','b','x',2,[CanonicalItem('b','text','Valve V-9',2,(0,0,1,1),'x')],{})
  self.assertEqual('moved',compute_delta(b,r)[0].change_type)
if __name__=='__main__':unittest.main()
