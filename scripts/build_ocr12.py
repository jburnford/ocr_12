#!/usr/bin/env python3
"""Build the ocr_12 tree (periodicals and books cited in The Tropical Agriculturist) from the Chandra 2 output on spark.

usage (on spark):  python3 -I build_ocr12.py OUT_DIR

Reads  /mnt/data/jic823/tropical_cited/ocr_out/_validation.tsv           (only PASS volumes are published)
       /mnt/data/jic823/tropical_cited/ocr_out/<stem>/<stem>/<stem>.md   and <stem>_metadata.json
       /mnt/data/jic823/tropical_cited/<publication>/<stem>/_metadata.json   (the archive.org item's metadata)
       /mnt/data/jic823/tropical_cited/_work/queue_images*.tsv            (publication name for each item)
Writes OUT_DIR/text/<publication>/<stem>/<stem>.md.gz and <stem>_metadata.json,
       OUT_DIR/manifest/volumes.tsv and excluded.tsv.
The run keeps growing: rebuild into a new folder and copy text/ and manifest/ over the repository.
Nothing in the source tree is changed.
"""
import csv, gzip, json, re, shutil, sys, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

T = Path("/mnt/data/jic823/tropical_cited")
OCR = T / "ocr_out"
OUT = Path(sys.argv[1])
if (OUT / "text").exists():
    sys.exit(f"{OUT}/text exists; build into a new folder")

ENGINE = "Chandra 2 (datalab-to/chandra-ocr-2)"
CONFIG = "chandra --include-headers-footers --paginate_output --max-output-tokens 16000 --no-images --no-html | vllm --max-model-len 40000"
# Two pilot volumes were run under hand-made names.
STEM_ITEM = {"indian_tea_gazette_1881_dli500394": "1881_in.ernet.dli.2015.500394",
             "ia_1883_vol11_dli43139": "1886_in.ernet.dli.2015.43139"}
DATE_NOTE = {"in.ernet.dli.2015.43139": "title page of vol. XI; the archive.org title says 1883"}
LATEST_PD = 1925          # later works need a licence on the scan to be published
MONTHS = dict(jan="January", feb="February", mar="March", apr="April", may="May", jun="June", jul="July",
              aug="August", sep="September", sept="September", oct="October", nov="November", dec="December")

csv.field_size_limit(10 ** 9)
pub_of = {}
for q in sorted((T / "_work").glob("queue_images*.tsv")):
    for r in csv.DictReader(open(q), delimiter="\t"):
        pub_of.setdefault(r["identifier"], r["publication"])
item_dir = {p.name: p for p in T.glob("*/*") if p.is_dir() and (p / "_metadata.json").exists()
            and not p.parent.name.startswith("_") and p.parent.name != "ocr_out"}


def one_value(v):
    return "; ".join(v) if isinstance(v, list) else (v or "")


def licence(m, year):
    r = (one_value(m.get("licenseurl")) + " " + one_value(m.get("rights"))).lower()
    if not r.strip() and "wellcomelibrary" in one_value(m.get("collection")):
        r = "by-nc/3.0"   # the Wellcome scans carry CC BY-NC 3.0; a few items lack the field
    if "by-nc-nd" in r or "by-nd" in r:
        return None, "scan licence forbids derivatives"
    if "by-nc/3.0" in r:
        return "CC-BY-NC-3.0", ""
    if "by-nc/4.0" in r:
        return "CC-BY-NC-4.0", ""
    if "by/4.0" in r:
        return "CC-BY-4.0", ""
    if "publicdomain" in r or not r.strip():
        if year and int(year) <= LATEST_PD:
            return "CC0-1.0", ""
        return None, f"published after {LATEST_PD} and the scan carries no licence"
    return None, f"rights statement needs checking: {r[:120]}"


def date_of(m, year):
    """(date, date_note). Wellcome volume fields: 'Vol. 19 (14 Apr. 1877)', 'Vol. 42 no. 22 (3 June 1893)',
    'Vol. 12. Index (1871)'; bound runs: 'no.23-57 (1880-1883) [incomplete]'."""
    v = one_value(m.get("volume"))
    g = re.search(r"\((\d{1,2}) ([A-Za-z]+)\.?\s*(1[89]\d\d)\)", v)
    if g and g.group(2)[:3].lower() in MONTHS:
        return f"{int(g.group(1))} {MONTHS[g.group(2)[:3].lower()]} {g.group(3)}", ""
    g = re.search(r"\(([A-Za-z]+)\.?\s*(1[89]\d\d)\)", v)
    if g and g.group(1)[:3].lower() in MONTHS:
        return f"{MONTHS[g.group(1)[:3].lower()]} {g.group(2)}", ""
    g = re.search(r"Index\s*\((1[89]\d\d)\)", v)
    if g:
        return g.group(1), "index to the volume"
    g = re.search(r"\((1[89]\d\d)-(1[89]\d\d)\)", v)
    if g:
        return f"{g.group(1)}-{g.group(2)}", "several issues bound in one scan (volume field on archive.org)"
    return year, DATE_NOTE.get(m.get("identifier"), "year from archive.org")


def one(stem):
    item = item_dir[STEM_ITEM.get(stem, stem)]
    ident = item.name.split("_", 1)[1]
    m = json.load(open(item / "_metadata.json"))
    year = item.name.split("_", 1)[0]
    lic, why = licence(m, year)
    pub = pub_of.get(ident, "")
    title = one_value(m.get("title")).replace(" [electronic resource]", "")
    vol = re.sub(r"\s+", " ", one_value(m.get("volume")))
    if lic is None:
        return "x", [stem, title, why]
    inner = STEM_ITEM.get(stem, stem)          # the pilot volumes keep the item name one level down
    src = OCR / stem / inner
    md, mj = src / f"{inner}.md", src / f"{inner}_metadata.json"
    folder = item.parent.name
    dest = OUT / "text" / folder / stem
    dest.mkdir(parents=True, exist_ok=True)
    with open(md, "rb") as fi, open(dest / f"{stem}.md.gz", "wb") as raw:
        with gzip.GzipFile(filename="", mode="wb", fileobj=raw, compresslevel=9, mtime=0) as fo:
            shutil.copyfileobj(fi, fo)
    shutil.copyfile(mj, dest / f"{stem}_metadata.json")
    j = json.load(open(mj))
    return "v", [stem, ident, pub, re.sub(r"\s+", " ", title), vol, *date_of(m, year), year,
                 j.get("num_pages", ""), md.stat().st_size,
                 sum(1 for pg in j.get("pages", []) if (pg.get("token_count") or 0) < 20),
                 one_value(m.get("contributor")), ENGINE, CONFIG,
                 time.strftime("%Y-%m-%d", time.gmtime(md.stat().st_mtime)), lic,
                 f"https://archive.org/details/{ident}", f"text/{folder}/{stem}/{stem}.md.gz"]


if __name__ == "__main__":
    passed = [r[1] for r in csv.reader(open(OCR / "_validation.tsv"), delimiter="\t") if r and r[0] == "PASS"]
    passed = sorted(set(passed))
    missing = [s for s in passed if STEM_ITEM.get(s, s) not in item_dir]
    assert not missing, missing[:10]
    with ProcessPoolExecutor(8) as ex:
        res = list(ex.map(one, passed, chunksize=16))
    vols = sorted((r for k, r in res if k == "v"), key=lambda r: (r[2], r[7], r[0]))
    excl = [r for k, r in res if k == "x"]
    (OUT / "manifest").mkdir(parents=True, exist_ok=True)
    with open(OUT / "manifest" / "volumes.tsv", "w", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(["volume_id", "ia_identifier", "publication", "title", "volume", "date", "date_note", "year", "pages",
                    "md_bytes", "near_empty_pages", "contributor", "ocr_engine", "ocr_config", "ocr_date", "licence",
                    "source_url", "text_path"])
        w.writerows(vols)
    with open(OUT / "manifest" / "excluded.tsv", "w", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(["volume_id", "title", "reason"])
        w.writerows(excl)
    print(len(vols), "volumes;", sum(int(r[8] or 0) for r in vols), "pages;", len(excl), "excluded")
