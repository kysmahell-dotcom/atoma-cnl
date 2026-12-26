# Atoma CNL — candidate for Thinknowlogy Block 1

A small deterministic controlled-language knowledge base, implemented independently
with AI assistance. Candidate scope: definitions 1, 2 and 3 of the public
[challenge](https://www.mafait.org/challenge) and [Block 1](https://www.mafait.org/block-1)
as accessed on 26 December 2026. The current offer advertises EUR 500 per accepted
definition, conditional on first qualifying implementation and sponsor judgment.
No acceptance, prior-claim clearance or award has been established.

## Running

Python 3.10+ with standard library only; no downloads, model, network or external data.

    python -m unittest -v
    python cli.py --language en
    python cli.py --language es

For example, enter a controlled sentence:

    Every glider has a wing.
    Nel is a glider.
    Nel is not a glider.

The engine derives the component-existence fact from the first two observations,
with a provenance set referencing both observations. The third observation
removes the membership and the unsupported existential conclusion. Alternative
grammatical views of the same logical relation can invalidate each other.
Use `:forget ID` to explicitly remove one active source observation.

## Design

- Language-specific controlled grammar parses open vocabulary into immutable typed
  atoms. Nothing about particular entities, objects or relationships is loaded at startup.
- Both input constructions for each defined equivalence map to the same atom:
  named relation, universal component, or universal type characteristic.
- Accepted observations, positive and negative, are stored independently from
  surface forms. Language-neutral inference derives existential components from
  universal component relations and memberships, retaining independent support sets.
- Revisions remove superseded observations and recompute supported consequences.
  Explicit negative observations override conflicting positive derived facts.
- Output composition uses grammar tokens and references to atom arguments rather
  than a lookup table of input/output sentences. English and Spanish grammars use
  the same semantics. Open-class names and nouns are read from inputs.

## Scope and limitations

The parser is intentionally a restricted grammar, not a general-purpose natural
language parser. It covers the two presentations of each of the three Block 1
relations, basic class membership and existential possession; no broad semantic
world knowledge, question processing, tense, full phonological article selection,
multi-word proper names, cross-language dictionary/translation or indefinite
conjunctions. The grammatical equivalences are the stipulated CNL conventions,
not claims about every possible meaning of ordinary language. This is a candidate
for sponsor review, not a claim that their complete nine-block system is matched.
The sponsor may consider the grammar insufficiently general; further definitions
and languages can be added without changing the atom data model. Public release
and prize submission remain pending authorization.

## Tests

9 test methods: 12 synthetic bidirectional equivalents, 400 named-relation
metamorphic cases, 2,000 randomized part/characteristic cases, 200 revision
scenarios, separate provenance and contradictory-evidence tests, malformed
input rejection and article regressions. An additional one-off run verified
all 6 source example pairs in both directions (12 checks). The test cases in
the suite use independently constructed vocabulary. No sponsor approval implied.
