#!/usr/bin/env python
"""Split the OCM spread scan into one page per printed page, with printed page labels.

PDF spread n holds printed 2n-2 (left half) and 2n-1 (right half). Dropped: front cover (spread 1
left), the CCWatershed advert in place of p4 (spread 3 left), back cover (spread 123 right).
Writes ocm_paged.pdf and page_offsets.json next to this script.
"""
import json
import os

import fitz

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = "ordo cantus missae.pdf"
OUT = "ocm_paged.pdf"
DROP = {0: "front cover", 4: "CCWatershed advert in place of p4", 245: "back cover"}

src = fitz.open(os.path.join(HERE, SRC))
out = fitz.open()
printed = []
for i, page in enumerate(src):
    w, h = page.rect.width, page.rect.height
    for side in (0, 1):
        p = 2 * i + side            # spread n=i+1: left 2n-2, right 2n-1
        if p in DROP:
            continue
        clip = fitz.Rect(side * w / 2, 0, (side + 1) * w / 2, h)
        new = out.new_page(width=w / 2, height=h)
        new.show_pdf_page(new.rect, src, i, clip=clip)
        printed.append(p)
out.set_page_labels([{"startpage": i, "style": "D", "firstpagenum": p, "prefix": ""}
                     for i, p in enumerate(printed) if i == 0 or p != printed[i - 1] + 1])
out.save(os.path.join(HERE, OUT), garbage=4, deflate=True)
json.dump({"file": OUT, "derived_from": f"{SRC} ({src.page_count} two-page spreads, split left/right)",
           "rule": "spread n: left = printed 2n-2, right = printed 2n-1",
           "removed": {f"printed {k}": v for k, v in DROP.items()},
           "pages": len(printed)},
          open(os.path.join(HERE, "page_offsets.json"), "w"), indent=2)
print(len(printed), "pages", printed[:6], printed[-3:])
