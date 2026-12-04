"""Build page_offsets.json and toc.json from the master PDF (labels and outline).
PDF pages 1-8 are a 2008 Sacred Music article, not part of the book."""
import json, os, fitz

HERE = os.path.dirname(os.path.abspath(__file__))
ROMAN = "I II III IV V VI VII VIII IX X XI XII XIII XIV XV XVI".split()


def printed(p):
    if p <= 8: return None
    if p <= 24: return ROMAN[p - 9]
    if p <= 584: return str(p - 24)
    if p <= 792: return f"[{p - 584}]"
    return f"{p - 792}*"


doc = fitz.open(os.path.join(HERE, "graduale_vaticana_1908.pdf"))
mapping = {str(p): printed(p) for p in range(1, doc.page_count + 1) if printed(p)}
json.dump({"rule": "pdf 1-8 skipped; 9-24 = I-XVI; 25-584 = pdf-24; 585-792 = [pdf-584]; 793-948 = (pdf-792)*",
           "mapping": mapping},
          open(os.path.join(HERE, "page_offsets.json"), "w", encoding="utf-8"), indent=1)
entries = [[lvl, title.strip(), printed(pg)] for lvl, title, pg in doc.get_toc() if printed(pg)]
with open(os.path.join(HERE, "toc.json"), "w", encoding="utf-8") as f:
    f.write('{"source": "PDF outline (CMAA); level-1 pages checked against the printed Index generalis",\n'
            ' "pdf_page_rule": "see page_offsets.json",\n "entries": [\n')
    f.write(",\n".join("  " + json.dumps(e, ensure_ascii=False) for e in entries) + "\n ]}\n")
print(len(mapping), "pages;", len(entries), "toc entries; level-1:", [(e[1], e[2]) for e in entries if e[0] == 1])
