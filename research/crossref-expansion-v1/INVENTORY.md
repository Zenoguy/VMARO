# Existing Crossref evidence inventory

Inventory completed before new metadata retrieval. Main was `2bb032e35efa72c766731d12e8ef20eac3f88b7c`. The original experiment uses matcher revision `e26567fb9a9e478e98fa63e5b74e15b095802341`. The frozen investigator ZIP SHA-256 is `2606d1ca022b4c7202b43021ee7ee5219100b31cfe2214c6eb9431b18882a671`. `inventory.json` records every original Crossref member's bytes and SHA-256, plus the replay script, log and investigator README. All files are inspected in place.

| Asset | Meaning and scope |
|---|---|
| `relation_scan.json` | 1,000 unique posted-content DOIs, with title, type and relation on all and author objects on 995. The archived capture was a Crossref `is-preprint-of` query with a 2019 lower date bound. It returned 995 distinct DOI targets, five with multiple claimants in the scan. The projected scan omitted date and venue fields. The original exact request URL and cursor were not preserved. |
| `preprint.json`, `publication.json`, `nature-other-preprint.json`, `target-0.json` through `target-9.json` | Thirteen endpoint responses with DOI, title, author arrays, deposit types, typed relationships and varying dates, venues and identifiers. Availability varies by deposit. |
| `selected.json`, `targets.txt`, `doi_ablation.py` | Five listed isolated pairs plus the script's explicit anchor pair make six positives. The selection manifest lists five additional competing deposits. The separate Nature three-record control adds a sixth competing-deposit check and reuses a publication from the selected positive set. |
| `retrieved_utc.txt`, `endpoints_completed_utc.txt` | Scan `2026-11-17T16:48:36Z`; endpoint retrieval completed by `2026-11-17T16:51:41Z`. Individual historical endpoint retrieval times are unavailable. |
| `doi.log` | Five unambiguous pairs merged with metadata; zero of all six merged after masking. The unrelated distinct-DOI control did not merge. The five constructed approvals/rejections are fixtures and stay outside the expanded sampling frame. |
| Task 2 `logs/crossref.log` | Fresh baseline replay of the frozen captures. It remains separate from candidate discovery. |

The archive is a source of leads, not an independent reference standard. Prefix concentration is substantial: 425 scan rows use 10.1158 and 370 use 10.21203. Hash ordering with prefix quotas can diversify this frame, but cannot turn it into a probability sample of all scholarly records. The original six positives, all historical controls, and the overlapping Nature group are reserved.
