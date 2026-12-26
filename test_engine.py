import unittest
from engine import KnowledgeBase, parse, render
class TestCNL(unittest.TestCase):
    def test_equivalence(self):
        pairs = [
            ('en','Rina is a pilot of Omar.','Omar has a pilot called Rina.'),
            ('en','Every robot has a sensor.','A sensor is part of every robot.'),
            ('en','Every kind of alloy has a specific melting point.','A melting point is characteristic for every kind of alloy.'),
            ('es','Lina es una amiga de Hugo.','Hugo tiene una amiga llamada Lina.'),
            ('es','Cada robot tiene un sensor.','Un sensor forma parte de cada robot.'),
            ('es','Cada tipo de metal tiene un punto específico.','Un punto es característico de cada tipo de metal.')]
        for lang,a,b in pairs:
            with self.subTest(a=a):
                x,y=parse(a,lang),parse(b,lang)
                self.assertEqual(x.atom,y.atom)
                self.assertEqual(render(x.atom,lang,x.lex,1-x.view),b)
                self.assertEqual(render(y.atom,lang,y.lex,1-y.view),a)
    def test_derive_and_retract(self):
        k=KnowledgeBase('en')
        self.assertEqual(k.facts,{})
        rule=k.tell('Every glider has a wing.')
        one=k.tell('Nel is a glider.')
        two=k.tell('Nel is a glider.')
        a=parse('Nel has a wing.','en').atom
        self.assertEqual(k.facts[a],{frozenset((rule,one)),frozenset((rule,two))})
        k.forget(one)
        self.assertIn(a,k.facts)
        k.forget(rule)
        self.assertNotIn(a,k.facts)
    def test_revision(self):
        k=KnowledgeBase('en')
        k.tell('Every glider has a wing.')
        k.tell('Nel is a glider.')
        a=parse('Nel has a wing.','en').atom
        k.tell('Nel is not a glider.')
        self.assertNotIn(a,k.facts)
        self.assertNotIn(parse('Nel is a glider.','en').atom,k.facts)
    def test_revision_equivalent_forms(self):
        k=KnowledgeBase('en')
        k.tell('Rina is a pilot of Omar.')
        k.tell('Omar does not have a pilot called Rina.')
        self.assertNotIn(parse('Rina is a pilot of Omar.','en').atom,k.facts)
        self.assertIn(parse('Rina is not a pilot of Omar.','en').atom,k.facts)
        self.assertEqual(len(k.facts),1)
    def test_unknowns_and_metamorphic(self):
        for lang in ('en','es'):
            for i in range(200):
                a,b,c = ('Nex'+str(i),'Zev'+str(i),'zorb'+str(i))
                s=f'{a} is a {c} of {b}.' if lang=='en' else f'{a} es un {c} de {b}.'
                parsed=parse(s,lang)
                alternative=render(parsed.atom,lang,parsed.lex,1)
                self.assertEqual(parse(alternative,lang).atom,parsed.atom)
    def test_specific_article(self):
        for a,b in [('Every kind of device has a specific output.','An output is characteristic for every kind of device.'),
                    ('Every kind of material has a specific elasticity.','An elasticity is characteristic for every kind of material.')]:
            x,y=parse(a,'en'),parse(b,'en')
            self.assertEqual(x.atom,y.atom)
            self.assertEqual(render(x.atom,'en',x.lex,1),b)
            self.assertEqual(render(y.atom,'en',y.lex,0),a)
    def test_all_definitions_randomized(self):
        for lang in ('en','es'):
            for i in range(500):
                for s in (f'Every xor{i} has a zorb{i}.',f'Every kind of xor{i} has a specific zorb{i}.') if lang=='en' else (f'Cada xor{i} tiene un zorb{i}.',f'Cada tipo de xor{i} tiene un zorb{i} específico.'):
                    x=parse(s,lang)
                    self.assertEqual(parse(render(x.atom,lang,x.lex,1),lang).atom,x.atom)
    def test_multiple_support_and_negative_exception(self):
        for lang in ('en','es'):
            for i in range(100):
                k=KnowledgeBase(lang)
                rule=k.tell('Every drone has a motor.' if lang=='en' else 'Cada dron tiene un motor.')
                member=k.tell(f'Xen{i} is a drone.' if lang=='en' else f'Xen{i} es un dron.')
                pos=parse(f'Xen{i} has a motor.' if lang=='en' else f'Xen{i} tiene un motor.',lang).atom
                self.assertEqual(k.facts[pos],{frozenset((rule,member))})
                neg=k.tell(f'Xen{i} does not have a motor.' if lang=='en' else f'Xen{i} no tiene un motor.')
                self.assertNotIn(pos,k.facts)
                k.forget(neg)
                self.assertIn(pos,k.facts)
                k.forget(member)
                self.assertNotIn(pos,k.facts)
    def test_reject_ungrammatical(self):
        k=KnowledgeBase('en')
        for s in ('','random text','Every a has a .','Elena is not.','Every family has a parent and a child.'):
            with self.assertRaises(ValueError):
                k.tell(s)
        self.assertEqual(k.facts,{})
if __name__=='__main__': unittest.main()
