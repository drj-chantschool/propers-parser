# Graduale Romanum, Vatican Edition (1908) — intake profile

| | |
|---|---|
| Book code | `GR08` (**not yet registered** in `p_sources`) |
| Master PDF | `gr08/graduale_vaticana_1908.pdf` (gitignored; a copy of `Dropbox/Chant/!References/Graduale Vaticana 1908.pdf`, CMAA scan, 948 pages) |
| Printed-page rule | `gr08/page_offsets.json` (made by `gr08/build_pages_and_toc.py`): pdf 1–8 skipped; I–XVI; 1–560; [1]–[208]; 1*–156*. Do **not** use `--labels`: the PDF labels are wrong for the front matter and write `[1`, `*1` |
| gregobase source | `gregobase_sources.id` = 1 (Graduale Romanum 1908): 1086 page rows, 1061 chants; its page forms (`12`, `[140]`, `93*`) match ours |
| Assignment authority | undecided (depends on scope) |
| Text layer | yes, OCR (good for running text, garbage over music) |
| Unit model | not decided |
| Contract README | `gr08/specs/README.md` (not written) |
| Producer instructions | `gr08/PRODUCER.md` (not written) |
| Loader | not written |

## Status

| Phase | State | Evidence (re-check with) |
|---|---|---|
| 0 Register | ✗ waiting on user | `SELECT * FROM p_sources WHERE source_code='GR08'` |
| 1 Page images | prepared, not seeded | 940 pages to seed; running heads checked against the mapping (2026-12-04) |
| 2 Structure | partial | `gr08/toc.json`, 679 entries from the PDF outline; only level-1 pages checked against the printed Index generalis; not loaded |
| 3 Index parsed | ✗ | alphabetical index of chants pp. 131*–143*; feasts 144*–149* |
| 4 Index resolved | ✗ | |
| 5 Epochs | ✗ | pre-1970 calendar; `lit_epoch` appears to have no slugs for it |
| 6 Content | ✗ | |
| 7 Questions | — | `tools/intake.py list --book GR08 --status open` |
| 8 Sweep | ✗ | |

## Stages (read by /book-batch)

No queues yet.

| Stage | Queue | Producer agent | Output | Validate | Load + verify |
|---|---|---|---|---|---|

Next, once registered:
`python tools/seed_books.py --book GR08 --pdf gr08/graduale_vaticana_1908.pdf --mapping gr08/page_offsets.json`
then `python tools/load_toc.py --book GR08 gr08/toc.json`.

## Layout notes

- Chant indices are by genre (Introitus, Gradualia, Versus alleluiatici, Sequentiae, Tractus,
  Offertoria, Communiones, Antiphonae, Hymni, Responsoria, Varia): `mode incipit . . . page`, two columns.
- Pages without a printed number (ornamented openers, blanks) take the arithmetic number.

## Known decisions for this book
- 2026-12-04 (user): OCM intake waits for this book, as almost all OCM citations are to it.
