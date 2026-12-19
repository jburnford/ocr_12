# ocr_12: raw OCR text

Machine-read text (Chandra 2) of periodicals and books that *The Tropical Agriculturist* (Colombo, 1881–1945) cites,
read from scans on the Internet Archive. This first release holds 687 volumes, 67,640 scan pages:

- ***The Chemist and Druggist*** (London), 683 weekly and monthly issues and volume indexes, 1871–1899, scanned by
  the Wellcome Library. Its market reports give prices, grades and origins of crude drugs, gums, oils and spices
  week by week.
- *The Chemist and Druggist, with Australasian Supplement* (1880–1883) and *The Chemist and Druggist of
  Australasia* (1886–1895), two bound runs from the Royal Botanic Gardens Victoria.
- *The Indian Tea Gazette* (1881) and *The Indian Agriculturist*, vol. XI (1886), from the Digital Library of India.

This is raw OCR, uncorrected, as the model produced it. It is a data repository: research projects cite and display
passages from these files. The landing page for all the OCR repositories is [jimclifford.ca/ocr](https://jimclifford.ca/ocr/).

**The collection grows.** OCR of the titles the *Tropical Agriculturist* cites is still running. New volumes are
added in later releases; each release's DOI fixes the set it holds (see *Releases*).

## Layout

| Path | What |
|---|---|
| `manifest/volumes.tsv` | One row per volume: id, archive.org identifier, publication, title, volume and issue as archive.org gives it, date, pages, OCR settings and date, licence, the scan it was read from (`source_url`), and the path of its text |
| `manifest/excluded.tsv` | Volumes read but not published here, with the reason (none in this release) |
| `text/<publication>/<id>/<id>.md.gz` | The whole volume as one gzipped Markdown file. Tables are HTML `<table>` elements |
| `text/<publication>/<id>/<id>_metadata.json` | Chandra's page metadata (page size, token counts), `page_num` = scan page |
| `scripts/build_ocr12.py` | Builds this tree from the OCR output |

`volume_id` is `<year>_<archive.org identifier>` (two early test volumes keep other names; `ia_identifier` gives the
item for every row). Read a file with `zcat`, or `gzip.open(path, "rt")` in Python.

**Page markers.** A line of the form `12------…` opens scan page 12 (pages count from 0, in the order of the scan;
page 0 has no marker). Running heads and page numbers are kept, so the printed page can be read from the page's first
line.

**Dates.** For the Wellcome issues, `date` is the issue date from archive.org's volume field (`Vol. 19 (14 Apr. 1877)`
gives 14 April 1877). Volume indexes carry the year (`date_note`: index to the volume). The two Australian runs bind
several years in one scan and carry the range. *The Indian Agriculturist* is dated 1886 from its title page; the
archive.org title says 1883. Archive.org holds few issues of *The Chemist and Druggist* before 1886, so the early
years are thin.

## Citing a passage

Cite the printed issue by date and page as usual, and point to the OCR text at a fixed commit, so that line numbers
never move:

    https://github.com/jburnford/ocr_12/blob/<commit>/text/<publication>/<id>/<id>.md.gz

with the scan page (from the page marker) and the line range in the unzipped file.

## OCR

Chandra 2 (`datalab-to/chandra-ocr-2`) served by vLLM, December 2026, on Alliance Canada GPU clusters:
`chandra --include-headers-footers --paginate_output --max-output-tokens 16000 --no-images --no-html`, vLLM
`--max-model-len 40000`. Every volume was checked before release: one page marker per scan page and no empty output.

Known limits of the model: rows of large tables (price lists, trade returns) can slip; images are not described; on
blank or near-blank pages it sometimes writes invented text. One example: scan page 91 of `1888_b19974760M0458`
repeats an "APPENDIX" paragraph that is not in the issue. Check a passage against the scan (`source_url`) before you
rely on it.

## Licences

- **CC BY-NC 3.0** (683 volumes, the Wellcome Library scans of *The Chemist and Druggist*): the scans are licensed
  [CC BY-NC 3.0](https://creativecommons.org/licenses/by-nc/3.0/) on the Internet Archive, so the OCR text carries the
  same licence. Credit: Wellcome Library. A few of these items lack the licence field on archive.org; they are part
  of the same Wellcome series and are treated the same.
- **CC0 1.0** (4 volumes): works printed before 1926 whose scans carry no licence (the Biodiversity Heritage Library
  marks the two Australian runs as public domain). The OCR text is dedicated to the public domain under
  [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/).

Each volume's licence is in `manifest/volumes.tsv`, column `licence`. If you hold rights in any work here, open an
issue and it will be removed.

## Releases

- **1.0.0** (December 2026): 687 volumes, 67,640 scan pages.

## Contact

Jim Clifford, HGIS Lab, University of Saskatchewan.
