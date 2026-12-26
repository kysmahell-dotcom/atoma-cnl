import unittest,random
from engine import KnowledgeBase,Atom,parse,render
class Block2(unittest.TestCase):
    def test_official_examples(self):
        k=KnowledgeBase()
        sc=k.tell('Every family has a parent and a child.')
        a=k.tell('Michael is a parent.')
        b=k.tell('Adam is a child.')
        c=k.tell('Peter has a parent.')
        d=k.tell('Ronald has a child.')
        expected={
        'A parent and a child are part of every family.':{frozenset([sc])},
        'Michael is part of a family.':{frozenset([sc,a])},
        'Michael has probably a child.':{frozenset([sc,a])},
        'Adam is part of a family.':{frozenset([sc,b])},
        'Adam has probably a parent.':{frozenset([sc,b])},
        'Peter is probably a child.':{frozenset([sc,c])},
        'Peter is probably part of a family.':{frozenset([sc,c])},
        'Ronald is probably a parent.':{frozenset([sc,d])},
        'Ronald is probably part of a family.':{frozenset([sc,d])}}
        found={x['sentence']:{frozenset(y) for y in x['evidence']} for x in k.conclusions()}
        for s,v in expected.items(): self.assertEqual(found[s],v)
    def test_two_languages_randomized(self):
        r=random.Random(20261226)
        cases=0
        for lang in ('en','es'):
            for i in range(1000):
                a,b,c='zel'+str(i),'tor'+str(i),'lor'+str(i)
                n='Name'+str(i)
                if lang=='en':
                    inputs=[f'Every {c} has a {a} and a {b}.',f'{n} is a {a}.',f'{n} has a {a}.']
                    neg=f'{n} is not a {b}.'
                else:
                    inputs=[f'Cada {c} tiene un {a} y un {b}.',f'{n} es un {a}.',f'{n} tiene un {a}.']
                    neg=f'{n} no es un {b}.'
                for verb in (1,2):
                    k=KnowledgeBase(lang)
                    seq=[inputs[0],inputs[verb]]
                    r.shuffle(seq)
                    for sentence in seq: k.tell(sentence)
                    if verb==1:
                        expected=[Atom('member',n,c),Atom('maybe_exists',n,b)]
                    else:
                        expected=[Atom('maybe_type',n,b),Atom('maybe_member',n,c)]
                    for a0 in expected: self.assertIn(a0,k.facts)
                    if verb==2:
                        k.tell(neg)
                        for a0 in expected: self.assertNotIn(a0,k.facts)
                    else:
                        idx=next(i for i,p in k.explicit.items() if p.atom.predicate=='joint')
                        k.forget(idx)
                        for a0 in expected: self.assertNotIn(a0,k.facts)
                    cases+=1
        self.assertEqual(cases,4000)
    def test_commutative_and_revision(self):
        k=KnowledgeBase()
        p=k.tell('Every station has a guard and a visitor.')
        q=k.tell('A visitor and a guard are part of every station.')
        self.assertEqual(k.explicit[p].atom,k.explicit[q].atom)
        x=k.tell('Tom has a guard.')
        a=Atom('maybe_member','Tom','station')
        self.assertEqual(k.facts[a],{frozenset([p,x]),frozenset([q,x])})
        k.forget(q)
        self.assertEqual(k.facts[a],{frozenset([p,x])})
        k.tell('Every station does not have a visitor and a guard.')
        self.assertNotIn(a,k.facts)
    def test_direct_evidence(self):
        k=KnowledgeBase()
        k.tell('Every family has a parent and a child.')
        k.tell('Peter has a parent.')
        k.tell('Peter is a child.')
        self.assertIn(Atom('member','Peter','family'),k.facts)
        self.assertNotIn(Atom('maybe_member','Peter','family'),k.facts)
        k.tell('Peter is not part of a family.')
        self.assertNotIn(Atom('member','Peter','family'),k.facts)
    def test_separate_parts_do_not_create_assumptions(self):
        k=KnowledgeBase()
        for s in ['Every family has a parent.','Every family has a child.','Peter has a parent.']: k.tell(s)
        self.assertFalse(any(x.predicate.startswith('maybe_') for x in k.facts))
    def test_contradicted_schema(self):
        k=KnowledgeBase()
        k.tell('Every family has a parent and a child.')
        k.tell('Every family does not have a child.')
        k.tell('Peter has a parent.')
        self.assertFalse(any(x.predicate.startswith('maybe_') for x in k.facts))
