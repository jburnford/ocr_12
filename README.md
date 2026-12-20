# ocr_12: raw OCR text

Machine-read text (Chandra 2) of periodicals and books that *The Tropical Agriculturist* (Colombo, 1881–1945) cites,
read from scans on the Internet Archive. Release 1.1.0 holds 2,135 volumes, 261,395 scan pages, printed 1871–1925:

- ***The Chemist and Druggist*** (London), 1,917 weekly issues and volume indexes, 1871–1921, scanned by the
  Wellcome Library, plus two bound runs of its Australasian editions (1880–1883, 1886–1895) from the Royal Botanic
  Gardens Victoria. Its market reports give prices, grades and origins of crude drugs, gums, oils and spices week by
  week. Archive.org holds few issues before 1886, so the early years are thin.
- ***The India Rubber World*** (New York), 79 issues and indexes, 1889–1925.
- ***The Indian Forester***, 69 volumes, 1875–1925.
- ***The Agricultural Gazette of New South Wales***, 36 volumes, 1890–1925.
- *The Pharmaceutical Journal and Transactions*, 11 bound volumes, 1873–1883 (Kew library, via the Biodiversity
  Heritage Library).
- *Bulletin of the Imperial Institute*, 11 volumes, 1904–1913.
- *Journal of the Society of Arts*, 8 volumes, 1881–1914.
- *The Rio News* (2 issues, 1879), *The Indian Tea Gazette* (1881) and *The Indian Agriculturist*, vol. XI (1886).

*The Economist* and *Nature*, also cited in the *Tropical Agriculturist* and read in the same run, have their own
repositories: [ocr_13](https://github.com/jburnford/ocr_13) and [ocr_14](https://github.com/jburnford/ocr_14).

This is raw OCR, uncorrected, as the model produced it. It is a data repository: research projects cite and display
passages from these files. The landing page for all the OCR repositories is [jimclifford.ca/ocr](https://jimclifford.ca/ocr/).

**The collection grows.** OCR of the titles the *Tropical Agriculturist* cites is still running. New volumes are
added in later releases; each release's DOI fixes the set it holds (see *Releases*). A release only adds volumes:
files already published do not change.

## Layout

| Path | What |
|---|---|
| `manifest/volumes.tsv` | One row per volume: id, archive.org identifier, publication, title, volume and issue as archive.org gives it, date, pages, OCR settings and date, licence, the scan it was read from (`source_url`), and the path of its text |
| `manifest/excluded.tsv` | Volumes read but not published here, with the reason (24 in this release, see *Licences*) |
| `text/<publication>/<id>/<id>.md.gz` | The whole volume as one gzipped Markdown file. Tables are HTML `<table>` elements |
| `text/<publication>/<id>/<id>_metadata.json` | Chandra's page metadata (page size, token counts), `page_num` = scan page |
| `scripts/build_cited.py` | Builds this tree (and ocr_13 and ocr_14) from the OCR output |
| `scripts/fetch_ia_meta.py` | Fetches archive.org item metadata for scans that went straight to a cluster |
| `scripts/build_ocr12.py` | The script that built release 1.0.0 |

`volume_id` is `<year>_<archive.org identifier>` (two early test volumes keep other names; `ia_identifier` gives the
item for every row). Read a file with `zcat`, or `gzip.open(path, "rt")` in Python.

**Page markers.** A line of the form `12------…` opens scan page 12 (pages count from 0, in the order of the scan;
page 0 has no marker). Running heads and page numbers are kept, so the printed page can be read from the page's first
line.

**Dates.** `date` is the issue date where archive.org gives one, in the volume field (`Vol. 19 (14 Apr. 1877)`) or the
item's date (*India Rubber World*). Otherwise `date_note` says what the date is:

- *index to the volume*: the year, or the months the index covers;
- *several issues bound in one scan*: the range from archive.org's volume field (the Australasian runs, the
  *Pharmaceutical Journal*);
- *year from archive.org*: only a year is known (most of the *Indian Forester*, *Agricultural Gazette*, *Bulletin*
  and *Journal of the Society of Arts* volumes). Check the title page in the text for the months covered.

*The Indian Agriculturist* is dated 1886 from its title page; the archive.org title says 1883.

## Citing a passage

Cite the printed issue by date and page as usual, and point to the OCR text at a fixed commit, so that line numbers
never move:

    https://github.com/jburnford/ocr_12/blob/<commit>/text/<publication>/<id>/<id>.md.gz

with the scan page (from the page marker) and the line range in the unzipped file.

## OCR

Chandra 2 (`datalab-to/chandra-ocr-2`) served by vLLM, December 2026, on Alliance Canada GPU clusters (Narval,
Rorqual, Trillium; `ocr_config` in the manifest is the same for all):
`chandra --include-headers-footers --paginate_output --max-output-tokens 16000 --no-images --no-html`, vLLM
`--max-model-len 40000`. Every volume was checked before release: one page marker per scan page and no empty output.

Known limits of the model: rows of large tables (price lists, trade returns) can slip; images are not described; on
blank or near-blank pages it sometimes writes invented text. One example: scan page 91 of `1888_b19974760M0458`
repeats an "APPENDIX" paragraph that is not in the issue. Check a passage against the scan (`source_url`) before you
rely on it.

## Licences

- **CC BY-NC 3.0** (1,915 volumes, the Wellcome Library scans of *The Chemist and Druggist*): the scans are licensed
  [CC BY-NC 3.0](https://creativecommons.org/licenses/by-nc/3.0/) on the Internet Archive, so the OCR text carries the
  same licence. Credit: Wellcome Library. A few of these items lack the licence field on archive.org; they are part
  of the same Wellcome series and are treated the same.
- **CC0 1.0** (220 volumes): works printed before 1926 whose scans carry no licence, or are marked public domain
  (the Biodiversity Heritage Library's wording), or "copyright not evaluated" (one *Journal of the Society of Arts*
  volume, 1892). The OCR text is dedicated to the public domain under
  [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/).
- **Not published** (24 volumes, listed in `manifest/excluded.tsv`): printed after 1925 with no licence on the scan
  (*India Rubber World* 1926–1929, *Agricultural Gazette of New South Wales* 1926–1942, *Indian Forester* 1930, 1938,
  1939).

Each volume's licence is in `manifest/volumes.tsv`, column `licence`. If you hold rights in any work here, open an
issue and it will be removed.

## Releases

- **1.1.0** (December 2026): 2,135 volumes, 261,395 scan pages. Carries *The Chemist and Druggist* on to 1921 and adds
  the other titles above; the 687 volumes of 1.0.0 are unchanged.
- **1.0.0** (December 2026): 687 volumes, 67,640 scan pages.

## Contact

Jim Clifford, HGIS Lab, University of Saskatchewan.
