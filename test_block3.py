import unittest,random
from engine import KnowledgeBase,Atom,parse
class Block3(unittest.TestCase):
    def check(self,k,s,evidence):
        a={x['sentence']:{frozenset(p) for p in x['evidence']} for x in k.conclusions()}
        self.assertEqual(a[s],{frozenset(p) for p in evidence})
    def test_quantity(self):
        k=KnowledgeBase()
        a=k.tell('John has 3 apples.')
        b=k.tell('Peter has 4 apples.')
        self.check(k,'John and Peter have 7 apples together.',[(a,b)])
        c=k.tell('Anna has 1 apple.')
        self.check(k,'John, Peter and Anna have 8 apples together.',[(a,b,c)])
        k.forget(c)
        self.check(k,'John and Peter have 7 apples together.',[(a,b)])
        d=k.tell('John has 6 apples.')
        self.check(k,'Peter and John have 10 apples together.',[(b,d)])
        self.assertNotIn('John and Peter have 7 apples together.',[x['sentence'] for x in k.conclusions()])
    def test_different_nouns_and_duplicates(self):
        k=KnowledgeBase()
        a=k.tell('John has 3 apples.')
        b=k.tell('John has 3 apples.')
        k.tell('Peter has 4 pears.')
        self.assertFalse(any(x.predicate=='quantity_group' for x in k.facts))
        c=k.tell('Anna has 4 apples.')
        self.check(k,'John and Anna have 7 apples together.',[(a,c),(b,c)])
        k.forget(a)
        self.check(k,'John and Anna have 7 apples together.',[(b,c)])
    def test_type_with_relations(self):
        k=KnowledgeBase()
        a=k.tell('Michael is a parent.')
        b=k.tell('John is a parent of Paul.')
        self.check(k,'Michael and John are parents.',[(a,b)])
        c=k.tell('Anna is a parent of Paul.')
        self.check(k,'Michael, John and Anna are parents.',[(a,b,c)])
        k.tell('John is not a parent.')
        self.check(k,'Michael and Anna are parents.',[(a,c)])
        k.forget(c)
        self.assertFalse(any(x.predicate=='type_group' for x in k.facts))
    def test_spanish(self):
        k=KnowledgeBase('es')
        a=k.tell('Juan tiene 1 manzana.')
        b=k.tell('Pedro tiene 4 manzanas.')
        self.check(k,'Juan y Pedro tienen 5 manzanas en total.',[(a,b)])
        c=k.tell('Juan es un profesor.')
        d=k.tell('Pedro es un profesor.')
        self.check(k,'Juan y Pedro son profesores.',[(c,d)])
    def test_generated_revision_and_negative_controls(self):
        rng=random.Random(20261226)
        for lang in ('en','es'):
            for i in range(1000):
                k=KnowledgeBase(lang)
                noun='luma'+str(i)+'a'
                n,m=rng.randint(2,100000),rng.randint(2,100000)
                verb='has' if lang=='en' else 'tiene'
                a=k.tell(f'Xen {verb} {n} {noun}s.')
                b=k.tell(f'Mez {verb} {m} {noun}s.')
                k.tell(f'Zal {verb} 900 other{i}s.')
                conj='and' if lang=='en' else 'y'
                v='have' if lang=='en' else 'tienen'
                end='together' if lang=='en' else 'en total'
                self.check(k,f'Xen {conj} Mez {v} {n+m} {noun}s {end}.',[(a,b)])
                k.forget(b)
                self.assertFalse(any(x.predicate=='quantity_group' for x in k.facts))
    def test_check_morphology(self):
        k=KnowledgeBase()
        a=k.tell('Dane has 1 box.')
        b=k.tell('Seth has 2 boxes.')
        self.check(k,'Dane and Seth have 3 boxes together.',[(a,b)])
        for s in ('Dane has 0 boxes.','Dane has -1 boxes.','Dane has 2 apples and pears.'):
            with self.assertRaises(ValueError):k.tell(s)
if __name__=='__main__':unittest.main()
