# Graduale Romanum, Vatican Edition (1908) — intake profile

| | |
|---|---|
| Book code | `GR08` (`p_sources` short_code `VE`; also `p_assignment_authority`) |
| Master PDF | `gr08/graduale_vaticana_1908.pdf` (gitignored; a copy of `Dropbox/Chant/!References/Graduale Vaticana 1908.pdf`, CMAA scan, 948 pages) |
| Printed-page rule | `gr08/page_offsets.json` (made by `gr08/build_pages_and_toc.py`): pdf 1–8 skipped; I–XVI; 1–560; [1]–[208]; 1*–156*. Do **not** use `--labels`: the PDF labels are wrong for the front matter and write `[1`, `*1` |
| gregobase source | `gregobase_sources.id` = 1 (Graduale Romanum 1908): 1086 page rows, 1061 chants; its page forms (`12`, `[140]`, `93*`) match ours |
| Assignment authority | `GR08`; calendar under `jurisdiction='EF'` |
| Text layer | yes, OCR (good for running text, garbage over music) |
| Unit model | not decided |
| Contract README | `gr08/specs/README.md` (not written) |
| Producer instructions | `gr08/PRODUCER.md` (not written) |
| Loader | not written |

## Status

| Phase | State | Evidence (re-check with) |
|---|---|---|
| 0 Register | ✓ 2026-12-04 | `SELECT * FROM p_sources WHERE source_code='GR08'` |
| 1 Page images | ✓ | 940 `books` rows; running heads checked against the mapping (2026-12-04) |
| 2 Structure | partial | `gr08/toc.json`, 679 entries from the PDF outline; only level-1 pages checked against the printed Index generalis; 679 `book_toc` rows loaded; unit count (denominator) still to do |
| 3 Index parsed | ✓ 2026-12-04 | 1,134 entries, 1,158 `chant_indices` rows (two-page entries make two rows) |
| 4 Index resolved | queued | 995 linked deterministically; 163 in `queues/index-rows.json` |
| 5 Epochs | proposed, awaiting user | `gr08/epoch_map.md` (from `build_epoch_map.py`): 256 reuse, 223 new, 62 to decide |
| 6 Content | ✗ | |
| 7 Questions | — | `tools/intake.py list --book GR08 --status open` |
| 8 Sweep | ✗ | |

## Stages (read by /book-batch)

| Stage | Queue | Producer agent | Output | Validate | Load + verify |
|---|---|---|---|---|---|
| index-pages | `gr08/queues/index-pages.json` | `index-page-parser` | `gr08/index/i<page, with * written as s>.json` (e.g. `i131s.json`) | `tools/load_index.py --book GR08 <file> --dry-run` | same without `--dry-run`; re-run dry-run → all unchanged |
| index-rows | `gr08/queues/index-rows.json` | `index-row-resolver` | `gr08/index/resolve/r<row_id>.json` | director re-checks the evidence against the page | `tools/apply_index_verdict.py <file> --commit` then `--verify` |

Brief extras per stage:
- index-pages:
  - Two columns, left then right. A line is `mode incipit . . . page`. No author, no printed entry
    numbers: `id` is the running ordinal from 1 on p131*.
  - Headings → `section_type`: Introitus `introitus`, Gradualia `graduale`, Versus alleluiatici
    `alleluia`, Sequentiae `sequentia`, Tractus `tractus`, Offertoria `offertorium`, Communiones
    `communio`, Antiphonae `antiphona`, Hymni `hymnus`, Responsoria `responsorium`, Varia `varia`.
    A heading can start mid-column.
  - Pages are strings exactly as `books` has them: `12`, `[132]`, `93*`. Brackets and asterisks matter.
  - Two target pages (`252, 268`) → two rows with the same `id`.
  - `— —` repeats the incipit above: write it out. Keep `(alter tonus)`, `(ad lib.)`,
    `(sec. mor. Rom.)` in `notes`, and printed `...` in the incipit.
  - Varia lines have no mode (`null`, no note needed); keep the genre word (Psalmus, Canticum,
    Litaniae) in `notes`.
  - `render_page.py` writes `*` as `s` in PNG names.

- index-rows:
  - gregobase source 1 is this edition; its pages use the same forms (`[140]`, `93*`).
  - The index misprints some modes (e.g. ids 538, 563; see `INTAKE_LOG.md` and row `notes`).
  - Index misprint (mode or incipit): keep the printed value; verdict `link`/`unmatched` (not
    `index_error`), and record the misprint in the row's `notes` via the index page JSON.
  - `render_page.py` writes `*` as `s` in PNG names.

## Director instructions
- 2026-12-04 (user): run hot until the 10th (a usage reset expires then): batch 15, 2-minute gap.

## Layout notes

- Chant indices are by genre (Introitus, Gradualia, Versus alleluiatici, Sequentiae, Tractus,
  Offertoria, Communiones, Antiphonae, Hymni, Responsoria, Varia): `mode incipit . . . page`, two columns.
- Pages without a printed number (ornamented openers, blanks) take the arithmetic number.

## Known decisions for this book
- 2026-12-04 (user): EF reuses existing `lit_epoch` slugs where appropriate (there is a lot of overlap);
  new slugs only where the day has no equivalent. EF does not transfer feasts such as Epiphany, so EF
  dates come from its own calendar rows, never copied from UNIVERSAL/US.
- Phase 5 to check: `proper_of_saints` and `lit_observance_resolved` carry rank per jurisdiction, but
  `lit_epoch.rank_code` is one value per slug; an EF temporale day with a different rank needs a plan.
- 2026-12-04 (user): short_code `VE`; full intake including content; calendar under `jurisdiction='EF'`.
- 2026-12-04 (user): OCM intake waits for this book, as almost all OCM citations are to it.
