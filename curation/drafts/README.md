# Drafted edges

One CSV per book (`Mark.csv`, `Matt.csv`, ...), written by a model's draft pass (docs/relations-plan.md), never by
hand into `curation/edges.csv`. The build (`build/drafts.py`) holds every row to the same checks as `edges.csv`, plus
the mention rule, and stops if any row fails.

Leading `#` lines record how the file was made (model, prompt version). They describe the draft, not the build.

```
# model: <model name>
# prompt: <prompt version>
subject,type,object,ref,quote,basis,antecedent,reason
```

| Column | Rule |
|---|---|
| `subject`, `object` | entity ids (names or `unnamed` people from `curation/unnamed.csv`) |
| `type` | a type in `curation/edge_types.csv` |
| `ref`, `quote` | the verse (an indexed book) and the exact words in it; the build records the span |
| `basis` | `drafted`: both ends are mentioned in the verse. `drafted+pronoun`: one end is a pronoun in the quote |
| `antecedent` | for `drafted+pronoun` only: `<id>@<ref>`, the end the pronoun stands for and where it is named (this verse or the one before) |
| `reason` | one line: why the verse states this |

Drafted edges ship with tier `drafted`. The graph draws them dashed and the graph and reader hide them until asked;
the Python library and MCP filter them with `tier`. To promote a draft, move the row to `curation/edges.csv` (with
its basis cleared or written out). To turn one down, move it to `rejected.csv` with a reason, so a later pass does
not propose it again; the build refuses a draft that is also curated or rejected.
