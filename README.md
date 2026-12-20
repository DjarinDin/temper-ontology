# temper-ontology

A structured ontology layer for Hermes agent stacks. Your agents stop
improvising definitions.

## The problem

An agent stack has no shared definitions. What counts as a "primary source"?
What does "urgent" mean? What is "done"? Every agent improvises. They drift.
They contradict each other. The motor is fine; the factory has no blueprint.

## The fix

An ontology is a YAML file of structured domain parameters — definitions,
qualifying criteria, and operative rules for the terms your work runs on. The
plugin renders these definitions after the memory block when Hermes builds
a new session prompt. Existing sessions keep their original prompts.

## Install

```bash
hermes plugins install https://github.com/DjarinDin/temper-ontology
```

Create `memories/ONTOLOGY.yaml` under the active Hermes profile's home
(default `~/.hermes/memories/ONTOLOGY.yaml`). To share a file across profiles,
set `TEMPER_ONTOLOGY_PATH` to its absolute path. A nonblank override takes
precedence even if the file is missing.

```yaml
research:
  primary_source:
    definition: "peer-reviewed research, or ultra-credible primary sources"
    qualifies:
      - peer-reviewed journals
      - arXiv preprints from research organisations
    does_not_qualify:
      - news outlets
      - podcasts and video
    rule: "a claim stands on a primary source or it does not ship"
```

Edit the file freely. The plugin re-reads it on the next session. No restart.
Missing or invalid YAML produces no section. Keep the rendered section,
including its tags, within 4,000 characters. If it is longer, the plugin
logs a warning and skips the entire section to avoid partial rules.

## The schema

See [docs/schema.md](docs/schema.md). Two levels: domains and parameters. Each
parameter carries a `definition`, optional `qualifies` / `does_not_qualify`
lists, and an operative `rule`. The value is in the negative space — the things
that are *not* acceptable.

Examples: [examples/](examples/).

## Why not OWL/RDF

Formal inference engines solve a problem most agent stacks don't have. The
consumer here is a language model reading plain text, not a DL reasoner. YAML
is readable by the humans who own the definitions, token-efficient, and
unambiguous enough that two agents apply it the same way. If your ontology ever
grows to where formal reasoning helps, the domain/parameter/qualifies structure
maps directly onto RDF class/instance/restriction. Start simple.

## License

MIT. The plugin and schema are open because trust requires inspectability. The
consulting that builds your ontology is the product; the ontology itself stays
yours.
