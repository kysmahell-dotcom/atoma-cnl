# Atoma CNL — candidate for Thinknowlogy Blocks 1–3

A small deterministic controlled-language knowledge base, implemented independently
with AI assistance. Initial candidate scope: definitions 1, 2 and 3 of the public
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

## Initial Block 1 scope and limitations

The parser is intentionally a restricted grammar, not a general-purpose natural
language parser. It covers the two presentations of each of the three Block 1
relations, basic class membership and existential possession; no broad semantic
world knowledge, question processing, tense, full phonological article selection,
multi-word proper names, cross-language dictionary/translation or indefinite
conjunctions. The grammatical equivalences are the stipulated CNL conventions,
not claims about every possible meaning of ordinary language. This is a candidate
for sponsor review, not a claim that their complete nine-block system is matched.
The sponsor may consider the grammar insufficiently general; further definitions
and languages can be added without changing the atom data model. Prize
acceptance remains pending sponsor evaluation.

## Initial Block 1 tests

9 test methods: 12 synthetic bidirectional equivalents, 400 named-relation
metamorphic cases, 2,000 randomized part/characteristic cases, 200 revision
scenarios, separate provenance and contradictory-evidence tests, malformed
input rejection and article regressions. An additional one-off run verified
all 6 source example pairs in both directions (12 checks). The test cases in
the suite use independently constructed vocabulary. No sponsor approval implied.

## Extension candidate — Block 2 (26 December 2026)

Adds indirect conversions, definitions 4, 5a, 5b, 6a and 6b of the
[official Block 2](https://www.mafait.org/block-2). The offer for this block is
EUR 500 + 250 + 250 + 250 + 250 = EUR 1,500 conditional on sponsor review
and first qualifying implementation. It is separate from the Block 1 candidate.
No award or sponsor acceptance is asserted.

The reasoning engine now treats conjunctions of component roles as a joint
schema, decomposes the schema into definite part relationships, and derives
the other role/possession as defeasible knowledge. Definite and tentative
predicates retain separate provenance; direct contradictions and withdrawal
of the supporting evidence retract tentative findings. Conjunction order is
normalized for logical equivalence, while the original word order is retained
for rendering. The same inference rules apply to English and Spanish grammars.
No specific family/person/object facts are initialized.

Example input (English):

    Every family has a parent and a child.
    Michael is a parent.
    Peter has a parent.
    Peter is not a child.

The associated unit suite checks the nine expected conclusion/assumption
sentences from the official Block 2 examples with exact support sets, 4,000
synthetic bilingual schema/evidence/revision scenarios with unknown nouns and
randomized input order, and contradictory schema, commutativity, multiple
support, and direct-evidence cases. The original nine Block 1 test methods
also pass. The original negative grammar test now rejects a malformed
conjunction instead of a well-formed newly supported conjunction.

This is a restricted-grammar extension, not a general natural language
reasoner or independently accepted prize claim. The treatment of conflicts
and assumptions is explicitly scoped to the challenge's conventions.

## Block 3 extension (definitions 7 and 8; candidate)

This separate extension represents quantified possession as typed facts
(subject, plural noun key, positive integer) and builds group facts from
distinct subjects with the same head noun. It also aggregates positive class
membership, including definite named relation facts, without aggregating
defeasible assumptions. Group proof sets carry one independent witness for
each distinct member. Changes to counts replace superseded counts and cause
the whole derived group to be recomputed; removal of facts retracts unsupported
groups. An explicit negative membership overrides grouping from named relations.

Both language realizers construct the group clause from referents, noun,
quantity and closed-class grammar tokens. English and Spanish regular noun
inflection is productive; irregular morphology, ambiguous inflections and
collective/shared possession are outside the current controlled fragment.
The system groups quantities asserted by different persons in the stipulated
challenge semantics, assumes no overlap unless separately addressed, and
does not claim unrestricted natural-language understanding. Group names
are displayed in evidence order. Groups are derived outputs; this extension
does not parse a newly asserted coordinated conclusion or implement Block 4
confirmation. It uses current maximum groups rather than emitting every
subset. These are intentional differences for sponsor review.

Run the full suite with `python -m unittest -v`. The six new test methods
include 2,000 generated bilingual count/retraction scenarios, examples of
definitions 7 and 8, singular/plural, unrelated nouns, duplicate support,
named relations, updated facts and negative controls. The previous 15 methods
continue to pass. AI-assisted development; no claim of sponsor approval or
payment. The official maximum for the two definitions is EUR 1,000, separate
from the prior pending Block 1 and 2 submissions.
