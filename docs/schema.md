# The Ontology Schema

A Temper ontology is a YAML file with two levels: **domains** and **parameters**.

```yaml
domain_name:
  parameter_name:
    definition: "one-line summary of what the term means in your operation"
    qualifies: [...]          # what counts / applies (optional list)
    does_not_qualify: [...]   # what does not count (optional list)
    rule: "the operative instruction"
    enforcement: "what happens when the rule is broken or the source is weak"
```

## The contract

1. **A domain is a area of your work where terms carry load.** Research,
   medical advice, coaching, legal review, brand voice, site conventions. If
   two people (or two agents) would use the same word and mean different
   things, that word needs a parameter.

2. **A parameter is a term your agents must apply consistently.** It has a
   `definition`, and usually a `rule`. The `qualifies` / `does_not_qualify`
   lists draw the boundary explicitly — the value is in the negative space,
   the things that are *not* acceptable.

3. **The ontology is injected verbatim, every session.** No retrieval, no
   similarity search, no "recall when relevant." Every agent session starts
   from the same definitions, in full. That is the whole point: the ontology
   is a shared floor, not a search result.

4. **Parameters are for classification, not storage.** Do not put facts in
   the ontology ("the server is at 10.0.0.1"). Put the *definitions* that
   govern how facts are judged ("a primary source is peer-reviewed research").
   Facts belong in memory; definitions belong in the ontology.

## Why YAML and not OWL/RDF

OWL and RDF bring formal inference, class hierarchies, and reasoners. That
machinery pays for itself when you have hundreds of interconnected classes and
need automated consistency checking. A working ontology for an agent stack has
five to ten parameters per domain. The consumer is a language model reading
plain text, not a DL reasoner. YAML is:

- readable and editable by the humans who own the definitions,
- token-efficient (the ontology competes with everything else for context),
- unambiguous enough that two agents apply it the same way.

If your ontology ever grows to where formal reasoning helps, the schema is
easy to lift into RDF — the domain/parameter/qualifies structure maps onto
class/instance/restriction directly. Start simple.

## Sizing

The plugin injects the rendered ontology with an 8,000-character budget. A
five-domain ontology with two parameters each renders to roughly 2,500
characters. Keep parameters terse: the definition and rule do the work, not
prose. If you exceed the budget, the plugin truncates — split the overflow
into a second, narrower ontology file and point `TEMPER_ONTOLOGY_PATH` at it.