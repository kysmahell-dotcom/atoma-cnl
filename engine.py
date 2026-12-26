"""A controlled language -> typed logical facts -> language realization pipeline."""
from dataclasses import dataclass, replace
from collections import defaultdict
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
GRAMMAR['en'].sort(key=lambda item: 0 if item[0]=='characteristic' else 1)

def parse(sentence, lang='en'):
    if lang not in GRAMMAR: raise ValueError("Unsupported language")
    if not isinstance(sentence,str) or not sentence.strip() or not sentence.strip().endswith('.'):
        raise ValueError("Expected a declarative CNL sentence ending in a period")
    sentence=' '.join(sentence.strip()[:-1].split())
    # Sentence-initial indefinites can be capitalized, but proper nouns retain case.
    if sentence.split(' ')[0].lower() in {'a','an','the','un','una','el','la'}:
        sentence=sentence[0].lower()+sentence[1:]
        # Proper name ambiguity avoided: article only applies to constructions 1.
    for pred,view,pattern in GRAMMAR[lang]:
        m=re.fullmatch(pattern,sentence)
        if not m: continue
        d=m.groupdict()
        subject=d.get('s') or d.get('c')
        value=d['v']; obj=d.get('o','')
        # Reserved grammar words may not be standalone open-class nouns.
        if value.lower() in {'a','an','the','un','una','el','la','not','no'} or subject.lower() in {'a','an','the','un','una'} or set(value.split()) & {'and','or','y','o','not','no','of','called','de','llamado','llamada'}:
            continue
        positive=not (d.get('neg') or d.get('verb')=='does not have')
        atom=Atom(pred, subject, value, obj, positive)
        article=d['a']
        if lang=='en' and (article=='the' or (pred=='characteristic' and view==0)):
            article='an' if value[0] in 'aeiou' else 'a'
        if lang=='es': article={'el':'un','la':'una'}.get(article,article)
        return Parsed(atom,view,{value:article})
    raise ValueError("Input outside supported controlled grammar: "+sentence)

def render(atom,lang,lex,view=0):
    """Compose a clause from typed relations, referring expressions and grammar tokens."""
    p,s,v,o,positive=atom.predicate,atom.subject,atom.value,atom.object,atom.positive
    if lang not in GRAMMAR: raise ValueError("Unsupported language")
    a=lex.get(v) or ('an' if lang=='en' and v[0] in 'aeiou' else 'a' if lang=='en' else 'un')
    noun=[a,v]
    if lang=='en':
        cop=['is'] if positive else ['is','not']
        has=['has'] if positive else ['does','not','have']
        universal=['every',s]
        kind=['every','kind','of',s]
        specific=['a','specific',v]
        if p=='named': words=[s,*cop,*noun,'of',o] if view==0 else [o,*has,*noun,'called',s]
        elif p=='part': words=[*universal,*has,*noun] if view==0 else [*noun,*cop,'part','of',*universal]
        elif p=='characteristic': words=[*kind,*has,*specific] if view==0 else [*noun,*cop,'characteristic','for',*kind]
        elif p=='type': words=[s,*cop,*noun]
        elif p=='exists': words=[s,*has,*noun]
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
        elif p=='type': words=[s,*cop,*noun]
        elif p=='exists': words=[s,*has,*noun]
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
        self.explicit={i:x for i,x in self.explicit.items() if x.atom!=atom.opposite()}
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
        self.facts=out
    def conclusions(self):
        results=[]
        for atom,supports in sorted(self.facts.items()):
            views=(0,1) if atom.predicate in {'named','part','characteristic'} else (0,)
            for view in views:
                results.append({'sentence':render(atom,self.lang,self.lex,view),
                                'evidence':[sorted(x) for x in sorted(supports,key=lambda x:tuple(sorted(x)))]})
        return results
