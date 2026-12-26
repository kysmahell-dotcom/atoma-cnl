"""A controlled language -> typed logical facts -> language realization pipeline."""
from dataclasses import dataclass, replace
from collections import defaultdict
from itertools import product
import re

@dataclass(frozen=True, order=True)
class Atom:
    predicate: str
    subject: str
    value: str
    object: str = ''
    positive: bool = True
    def opposite(self):
        return replace(self, positive=not self.positive)

@dataclass(frozen=True)
class Parsed:
    atom: Atom
    view: int
    lex: dict

# Open-class vocabulary is supplied solely by the sentence. Closed-class
# grammar is the only predefined vocabulary. The relation vocabulary lives
# in the logical representation, independent of either surface language.
N = r"[A-ZÀ-ÖØ-Þ][\w'’-]*"
C = r"[a-zà-öø-ÿ][\w'’-]*(?: [a-zà-öø-ÿ][\w'’-]*)*?"
ENART = r"a|an|the"
ESART = r"un|una|el|la"
def slot(name, pattern): return f"(?P<{name}>{pattern})"
s=slot("s",N); o=slot("o",N); v=slot("v",C); c=slot("c",C)
def art(pattern): return slot("a",pattern)
ea,sa=art(ENART),art(ESART)

# Input grammar specifies composition of semantic slots, not a database of
# examples. Alternate grammatical constructions map to the same Atom.
GRAMMAR={
'en': [
('named',0, rf'{s} is (?P<neg>not )?(?:{ea}) {v} of {o}'),
('named',1, rf'{o} (?P<verb>has|does not have) (?:{ea}) {v} called {s}'),
('part',0, rf'Every {c} (?P<verb>has|does not have) (?:{ea}) {v}'),
('part',1, rf'(?:{ea}) {v} is (?P<neg>not )?part of every {c}'),
('characteristic',0, rf'Every kind of {c} (?P<verb>has|does not have) (?:{ea}) specific {v}'),
('characteristic',1, rf'(?:{ea}) {v} is (?P<neg>not )?characteristic for every kind of {c}'),
('type',0, rf'{s} is (?P<neg>not )?(?:{ea}) {v}'),
('exists',0, rf'{s} (?P<verb>has|does not have) (?:{ea}) {v}'),
],
'es': [
('named',0, rf'{s} (?P<neg>no )?es (?:{sa}) {v} de {o}'),
('named',1, rf'{o} (?P<neg>no )?tiene (?:{sa}) {v} llamad[oa] {s}'),
('characteristic',0, rf'Cada tipo de {c} (?P<neg>no )?tiene (?:{sa}) {v} específic[oa]'),
('characteristic',1, rf'(?:{sa}) {v} (?P<neg>no )?es característic[oa] de cada tipo de {c}'),
('part',0, rf'Cada {c} (?P<neg>no )?tiene (?:{sa}) {v}'),
('part',1, rf'(?:{sa}) {v} (?P<neg>no )?forma parte de cada {c}'),
('type',0, rf'{s} (?P<neg>no )?es (?:{sa}) {v}'),
('exists',0, rf'{s} (?P<neg>no )?tiene (?:{sa}) {v}'),
]}
# Characteristic must precede generic part, to avoid ambiguity.
# Conjoined components are a single joint schema; independent parts do
# not entail the defeasible co-role relationship.
w=slot("w",C)
a2=slot("a2",ENART); sa2=slot("a2",ESART)
GRAMMAR['en'][:0]=[
 ('joint',0,rf'Every {c} (?P<verb>has|does not have) {ea} {v} and {a2} {w}'),
 ('joint',1,rf'{ea} {v} and {a2} {w} are (?P<neg>not )?part of every {c}'),
 ('member',0,rf'{s} is (?P<neg>not )?part of {ea} {v}'),
]
GRAMMAR['es'][:0]=[
 ('joint',0,rf'Cada {c} (?P<neg>no )?tiene {sa} {v} y {sa2} {w}'),
 ('joint',1,rf'{sa} {v} y {sa2} {w} (?P<neg>no )?forman parte de cada {c}'),
 ('member',0,rf'{s} (?P<neg>no )?forma parte de {sa} {v}'),
]
GRAMMAR['en'].sort(key=lambda item: 0 if item[0]=='characteristic' else 1)


# Productive regular-noun morphology; no stored domain vocabulary.
def pluralize(noun,lang):
    parts=noun.split()
    word=parts[-1]
    if lang=='en':
        if re.search(r'[^aeiou]y$',word): word=word[:-1]+'ies'
        elif word.endswith(('s','x','z','ch','sh')): word+='es'
        else: word+='s'
    else:
        if word.endswith('z'): word=word[:-1]+'ces'
        elif word[-1] in 'aeiouáéó': word+='s'
        else: word+='es'
    return ' '.join(parts[:-1]+[word])

def coordinate(names,lang):
    return ', '.join(names[:-1])+(' and ' if lang=='en' else ' y ')+names[-1]

def parse(sentence, lang='en'):
    if lang not in GRAMMAR: raise ValueError("Unsupported language")
    if not isinstance(sentence,str) or not sentence.strip() or not sentence.strip().endswith('.'):
        raise ValueError("Expected a declarative CNL sentence ending in a period")
    sentence=' '.join(sentence.strip()[:-1].split())
    # Sentence-initial indefinites can be capitalized, but proper nouns retain case.
    if sentence.split(' ')[0].lower() in {'a','an','the','un','una','el','la'}:
        sentence=sentence[0].lower()+sentence[1:]
        # Proper name ambiguity avoided: article only applies to constructions 1.
    # Counts use an explicit typed numerical predicate; positive integers
    # and regular noun inflection are part of the controlled grammar.
    counted=re.fullmatch(rf'{s} '+('has' if lang=='en' else 'tiene')+rf' (?P<n>[1-9][0-9]*) {v}',sentence)
    if counted:
        d=counted.groupdict()
        noun=d['v']; count=int(d['n'])
        if not set(noun.split()) & {'and','or','y','o','not','no','of','called','de','llamado','llamada'}:
            plural=pluralize(noun,lang) if count==1 else noun
            return Parsed(Atom('quantity',d['s'],plural,str(count)),0,{('count-form',d['s'],plural,str(count)):noun})
        raise ValueError('Conjoined or relational count unsupported')
    for pred,view,pattern in GRAMMAR[lang]:
        m=re.fullmatch(pattern,sentence)
        if not m: continue
        d=m.groupdict()
        subject=d.get('s') or d.get('c')
        value=d['v']; obj=d.get('o') or d.get('w') or ''
        # Reserved grammar words may not be standalone open-class nouns.
        if value.lower() in {'a','an','the','un','una','el','la','not','no'} or subject.lower() in {'a','an','the','un','una'} or set(value.split()) & {'and','or','y','o','not','no','of','called','de','llamado','llamada'}:
            continue
        positive=not (d.get('neg') or d.get('verb')=='does not have')
        if pred=='joint' and (obj==value or set(obj.split()) & {'and','or','y','o','not','no','of','called','de','llamado','llamada'}):
            continue
        atom=Atom(pred, subject, value, obj, positive)
        article=d['a']
        if lang=='en' and (article=='the' or (pred=='characteristic' and view==0)):
            article='an' if value[0] in 'aeiou' else 'a'
        if lang=='es': article={'el':'un','la':'una'}.get(article,article)
        lex={value:article}
        if pred=='joint':
            other=d['a2']
            if lang=='es': other={'el':'un','la':'una'}.get(other,other)
            lex[obj]=other
            # Joint conjunction commutes, independent of input order.
            if obj<value: atom=replace(atom,value=obj,object=value)
            lex[('joint-order',atom.subject,atom.value,atom.object)]=(value,obj)
        return Parsed(atom,view,lex)
    raise ValueError("Input outside supported controlled grammar: "+sentence)

def render(atom,lang,lex,view=0):
    """Compose a clause from typed relations, referring expressions and grammar tokens."""
    p,s,v,o,positive=atom.predicate,atom.subject,atom.value,atom.object,atom.positive
    if lang not in GRAMMAR: raise ValueError("Unsupported language")
    if p=='quantity':
        noun=lex.get(('count-form',s,v,o),v)
        return f"{s} {'has' if lang=='en' else 'tiene'} {o} {noun}."
    if p in {'quantity_group','type_group'}:
        names=coordinate(s.split('|'),lang)
        if p=='type_group':
            return f"{names} {'are' if lang=='en' else 'son'} {pluralize(v,lang)}."
        return f"{names} {'have' if lang=='en' else 'tienen'} {o} {v} {'together' if lang=='en' else 'en total'}."
    a=lex.get(v) or ('an' if lang=='en' and v[0] in 'aeiou' else 'a' if lang=='en' else 'un')
    noun=[a,v]
    other=[lex.get(o) or ('an' if lang=='en' and o and o[0] in 'aeiou' else 'a' if lang=='en' else 'un'),o]
    if p=='joint' and lex.get(('joint-order',s,v,o))==(o,v): noun,other=other,noun
    probable=p.startswith('maybe_')
    if probable: p=p[6:]
    if lang=='en':
        cop=['is'] if positive else ['is','not']
        has=['has'] if positive else ['does','not','have']
        universal=['every',s]
        kind=['every','kind','of',s]
        specific=['a','specific',v]
        if p=='named': words=[s,*cop,*noun,'of',o] if view==0 else [o,*has,*noun,'called',s]
        elif p=='part': words=[*universal,*has,*noun] if view==0 else [*noun,*cop,'part','of',*universal]
        elif p=='characteristic': words=[*kind,*has,*specific] if view==0 else [*noun,*cop,'characteristic','for',*kind]
        elif p=='joint': words=[*universal,*has,*noun,'and',*other] if view==0 else [*noun,'and',*other,'are',*(['not'] if not positive else []),'part','of',*universal]
        elif p=='member': words=[s,*cop,*(['probably'] if probable else []),'part','of',*noun]
        elif p=='type': words=[s,*cop,*(['probably'] if probable else []),*noun]
        elif p=='exists': words=[s,*has,*(['probably'] if probable else []),*noun]
        else: raise ValueError('Unknown predicate')
    else:
        neg=[] if positive else ['no']
        cop=[*neg,'es']; has=[*neg,'tiene']
        gender='a' if a=='una' else 'o'
        universal=['cada',s]
        kind=['cada','tipo','de',s]
        if p=='named': words=[s,*cop,*noun,'de',o] if view==0 else [o,*has,*noun,'llamad'+gender,s]
        elif p=='part': words=[*universal,*has,*noun] if view==0 else [*noun,*neg,'forma','parte','de',*universal]
        elif p=='characteristic': words=[*kind,*has,*noun,'específic'+gender] if view==0 else [*noun,*cop,'característic'+gender,'de',*kind]
        elif p=='joint': words=[*universal,*has,*noun,'y',*other] if view==0 else [*noun,'y',*other,*neg,'forman','parte','de',*universal]
        elif p=='member': words=[s,*neg,'forma',*(['probablemente'] if probable else []),'parte','de',*noun]
        elif p=='type': words=[s,*cop,*(['probablemente'] if probable else []),*noun]
        elif p=='exists': words=[s,*has,*(['probablemente'] if probable else []),*noun]
        else: raise ValueError('Unknown predicate')
    result=' '.join(words)
    return result[0].upper()+result[1:]+'.'

class KnowledgeBase:
    """Revision by latest explicit evidence; minimal provenance sets; no world facts at startup."""
    def __init__(self, lang='en'):
        if lang not in GRAMMAR: raise ValueError('Unsupported language')
        self.lang=lang
        self.explicit={}
        self.facts={}
        self.lex={}
        self._next=1
    def tell(self, sentence):
        parsed=parse(sentence,self.lang)
        atom=parsed.atom
        # A contradictory new observation removes active earlier observations,
        # including alternate constructions of the same logical atom.
        self.explicit={i:x for i,x in self.explicit.items() if x.atom!=atom.opposite()
                       and not (atom.predicate=='quantity' and x.atom.predicate=='quantity'
                                and (x.atom.subject,x.atom.value)==(atom.subject,atom.value)
                                and x.atom.object!=atom.object)}
        i=self._next
        self._next+=1
        self.explicit[i]=parsed
        self._recompute()
        return i
    def forget(self,i):
        if i not in self.explicit: raise KeyError(i)
        del self.explicit[i]
        self._recompute()
    def _recompute(self):
        self.lex={}
        base=defaultdict(set)
        for i,p in self.explicit.items():
            self.lex.update(p.lex)
            base[p.atom].add(frozenset((i,)))
        # The same relation may be asserted in either voice. Additionally, a
        # universally possessed component and instance membership entail a
        # component-existence fact (in this stipulated controlled language).
        out={a:set(supports) for a,supports in base.items()}
        universals=[a for a in base if a.positive and a.predicate=='part']
        memberships=[a for a in base if a.positive and a.predicate=='type']
        for u in universals:
            for m in memberships:
                if m.value!=u.subject: continue
                conclusion=Atom('exists',m.subject,u.value)
                if conclusion.opposite() in base: continue
                supports=out.setdefault(conclusion,set())
                for us in base[u]:
                    for ms in base[m]:
                        supports.add(us|ms)
        # Typed rules derive definite and defeasible judgments separately.
        # Negative/direct evidence is stronger than an assumption.
        def add(conclusion, premises):
            underlying=replace(conclusion,predicate=conclusion.predicate.removeprefix('maybe_'))
            if underlying.opposite() in base or (conclusion.predicate.startswith('maybe_') and underlying in out):
                return
            supports={frozenset()}
            for premise in premises:
                supports={a|b for a in supports for b in out[premise]}
            dst=out.setdefault(conclusion,set())
            dst.update(supports)
            # Remove nonminimal proofs.
            out[conclusion]={a for a in dst if not any(b<a for b in dst)}
        schemas=[a for a in base if a.positive and a.predicate=='joint']
        active=[]
        for schema in schemas:
            parts=[Atom('part',schema.subject,r) for r in (schema.value,schema.object)]
            if any(p.opposite() in base for p in parts):
                # A conflicting component makes this joint schema unusable.
                out.pop(schema,None)
                continue
            active.append(schema)
            for p in parts: add(p,[schema])
        # First compute definite consequences of all active schemata.
        for schema in active:
            for role in (schema.value,schema.object):
                part=Atom('part',schema.subject,role)
                for e in base:
                    if e.positive and e.predicate=='type' and e.value==role:
                        add(Atom('member',e.subject,schema.subject),[e,part])
                        # Membership of the whole class (not mere participation).
                    if e.positive and e.predicate=='type' and e.value==schema.subject:
                        add(Atom('exists',e.subject,role),[e,part])
        # Then derive assumptions, never allowing them to defeat direct evidence.
        for schema in active:
            for role in (schema.value,schema.object):
                opposite=schema.object if role==schema.value else schema.value
                for e in base:
                    if not e.positive or e.value!=role: continue
                    if e.predicate=='type':
                        add(Atom('maybe_exists',e.subject,opposite),[schema,e])
                    elif e.predicate=='exists':
                        add(Atom('maybe_type',e.subject,opposite),[schema,e])
        # Finally derive tentative membership with all supporting proofs.
        for schema in active:
            for role in (schema.value,schema.object):
                part=Atom('part',schema.subject,role)
                for e in list(out):
                    if e.positive and e.predicate=='maybe_type' and e.value==role:
                        add(Atom('maybe_member',e.subject,schema.subject),[e,part])
        for atom in list(out):
            if atom.predicate.startswith('maybe_') and replace(atom,predicate=atom.predicate[6:]) in out:
                del out[atom]
        # Group active facts by logical noun and distinct referents.
        # Every member contributes exactly once, regardless of duplicate
        # observations. Each proof carries one support per member.
        counts=defaultdict(dict)
        types=defaultdict(lambda:defaultdict(set))
        for atom in base:
            if not atom.positive: continue
            if atom.predicate=='quantity':
                counts[atom.value][atom.subject]=atom
            if atom.predicate in {'type','named'}:
                if Atom('type',atom.subject,atom.value,positive=False) not in base:
                    types[atom.value][atom.subject].update(base[atom])
        for noun,entries in counts.items():
            if len(entries)<2: continue
            names=sorted(entries,key=lambda n:min(min(p) for p in base[entries[n]]))
            group=Atom('quantity_group','|'.join(names),noun,str(sum(int(entries[n].object) for n in names)))
            add(group,[entries[n] for n in names])
        for noun,entries in types.items():
            if len(entries)<2: continue
            names=sorted(entries,key=lambda n:min(min(p) for p in entries[n]))
            group=Atom('type_group','|'.join(names),noun)
            proofs={frozenset().union(*ps) for ps in product(*(entries[n] for n in names))}
            out[group]={a for a in proofs if not any(b<a for b in proofs)}
        self.facts=out
    def conclusions(self):
        results=[]
        for atom,supports in sorted(self.facts.items()):
            views=(0,1) if atom.predicate in {'named','part','characteristic','joint'} else (0,)
            for view in views:
                results.append({'sentence':render(atom,self.lang,self.lex,view),
                                'evidence':[sorted(x) for x in sorted(supports,key=lambda x:tuple(sorted(x)))]})
        return results
