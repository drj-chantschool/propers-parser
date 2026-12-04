# Ordo Cantus Missae (editio typica altera, 1987) — intake profile

| | |
|---|---|
| Book code | `OCM` (`p_sources`, `p_assignment_authority`, `books.book`) |
| Master PDF | `OCM/ocm_paged.pdf` (gitignored), made by `OCM/split_spreads.py` from the spread scan `ordo cantus missae.pdf` |
| Printed-page rule | PDF labels stamped = printed pages (`page_offsets.json`). p4 is absent from the scan (advert in its place) |
| gregobase source | 0 = none |
| Assignment authority | `OCM` |
| Text layer | yes, OCR (noisy; `ocr.txt` is the spread-level dump) |
| Unit model | not decided. The book is organised by entry number (n. 1–525), not by page |
| Contract README | `OCM/specs/README.md` (not written) |
| Producer instructions | `OCM/PRODUCER.md` (not written) |
| Loader | not written |

## Status

| Phase | State | Evidence (re-check with) |
|---|---|---|
| 0 Register | ✓ | `SELECT * FROM p_sources WHERE source_code='OCM'` (notes is NULL) |
| 1 Page images | ✓ | 243 rows in `books`; every running head checked against its label (2026-12-03) |
| 2 Structure | partial | `OCM/toc.json`, 109 rows in `book_toc`; unit count and unit model open |
| 3 Index parsed | ✗ | pp. 205–231; waits on the row model |
| 4 Index resolved | ✗ | |
| 5 Epochs | ✗ | |
| 6 Content | ✗ | |
| 7 Questions | — | `tools/intake.py list --book OCM --status open` |
| 8 Sweep | ✗ | |

## Stages (read by /book-batch)

No queues yet.

| Stage | Queue | Producer agent | Output | Validate | Load + verify |
|---|---|---|---|---|---|

## Layout notes

- Index cantuum (pp. 205–231): `Incipit, n, n, n.` — the numbers are **entry numbers (nn.), not pages**.
  Qualifiers such as `100 (A, B)`, `117 (II, 5)`, `395 bis`. No mode, no author.
- `*` (p. 205): chant newly brought into use, melody taken from manuscripts and notated in this book at
  the first number cited.
- Index headings include Introitus, Gradualia, Versus alleluiatici, Offertoria, Communiones; then Cantus
  in diversis ritibus occurrentes (Antiphonae, Psalmi, Responsoria, Responsa, Varia) and Cantus in
  Ordine Missae occurrentes. Responsa and the Ordo Missae group have no `section_type` key yet.
- Most Masses cite chants by incipit or say "Ut in Grad. Rom."; only some chants are engraved.
- n. 357 is only a pointer on p. 132; its content is in the appendix, p. 169.
- n. 486 is marked "tollitur" (p. 169), yet the index (p. 229) still cites it for *Commendo spiritum meum*.

## Known decisions for this book
- 2026-12-04 (user): **OCM intake is paused until the Vatican Edition Graduale is taken in**, because
  almost all OCM citations are to it. The user will do that in another session. The index row model,
  linking method and unit model are still undecided; revisit them after that intake.
