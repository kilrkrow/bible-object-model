# Pattern edges

Edges a script reads from text with a fixed shape, not from judgement. Today that is `build/genealogy.py`: `parent_of`
from "X begat Y" (Matthew 1, Genesis 5 and 11, Ruth 4) and Luke 3's "which was the son of" chain.

```
python build/build.py && python build/genealogy.py && python build/build.py
```

| File | What it is |
|---|---|
| `<Book>.csv` | rows whose two names both have a mention at that place in the verse. Same format and checks as `curation/drafts/` (see its README), basis `pattern`. A row may name an `antecedent` when the son is named at the end of the verse before (Luke 3). The edges ship with tier `pattern`. |
| `waiting.csv` | links the script found but cannot place yet: the book's names are not indexed, or one name has no mention there. The build does not read it. Once the names are indexed, rebuild and run the script again, and the rows move into `<Book>.csv`. |

Do not edit these files by hand; a test fails if they differ from what the script writes. A hand row in
`curation/edges.csv` wins: the script leaves out any row already there (all of Ruth 4:18-22). To turn a pattern row
down, list it in `curation/drafts/rejected.csv` with a reason.
