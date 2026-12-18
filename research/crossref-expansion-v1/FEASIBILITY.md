# Crossref expansion discovery and feasibility

## Evidence-supported candidate pool

| Discovery frame | Same work | Different works | Unresolved | Screened out |
|---|---:|---:|---:|---:|
| A · Archived explicit-relationship scan | 10 | 0 | 14 | 8 |
| B · arXiv/publication pilot | 5 | 0 | 0 | 0 |
| C · Additional Crossref claimants | 1 | 0 | 11 | 0 |
| D · Hard contrast pairs | 0 | 4 | 0 | 0 |
| **Total** | **16** | **4** | **25** | **8** |

These 53 new leads comprise 86 distinct DOI records. The 45 screened-in comparisons use 70 DOI records in 27 preliminary dependency blocks. Sixteen positive links correspond to **15 distinct scholarly works** on public evidence. The ChemRxiv and Copernicus preprints for *Paramagpy* share a publication. Four hard-negative orientations represent **two related-work contrast blocks**, ResNet versus Identity Mappings and Fast R-CNN versus Faster R-CNN. No author or second-reviewer vote was fabricated. Labels in the evidence manifest are source-backed first-pass assessments.

Publisher and repository statements support ten frame-A positives. For example, JMIR connects its dated preprint and published record for the voice-assistants article, and EGUsphere expressly lists the journal article based on its GPS-delay preprint. The ChemRxiv *Paramagpy* manuscript is identified in the author supplement and matches the journal work. [JMIR publisher version statement](https://humanfactors.jmir.org/2022/1/e34674/) · [EGUsphere journal-version listing](https://egusphere.copernicus.org/preprints/2023/egusphere-2023-613/) · [Paramagpy preprint identified in author supplement](https://mr.copernicus.org/preprints/mr-2019-3/mr-2019-3-supplement.pdf#page=7)

The arXiv pilot uses those repository records and independent publisher, proceedings or publication-index records. For BERT the arXiv and ACL records match on the full byline, title and study. The five arXiv DOIs are DataCite-registered and their captured Crossref publication deposits carry no matching Crossref version edge. Keep this **registry-mixed** missing-edge subgroup distinct from pairs with two successfully captured Crossref deposits and missing links. OpenAlex returned a work for the JMIR article and was used for discovery corroboration only. [BERT on arXiv](https://arxiv.org/abs/1810.04805) · [BERT in ACL Anthology](https://aclanthology.org/N19-1423/) · [OpenAlex metadata and work locations](https://help.openalex.org/data/works/dois/)

## Gaps to adjudicate

- **A01–A04** are figure, data or appendix objects rather than preprint manuscripts. In two cases the current claimant relation switched to a supplemental relationship even though a publication record still carries a has-preprint assertion. The four objects remain logged outside the benchmark. **A21, A22 and A24** are removal notices. **A23** points to another posted-content deposit and lacks an established publication endpoint. These eight screening exclusions do not count as confirmed hard negatives.
- **A29** is the one screened-in candidate with missing core fields in the retrieved endpoint metadata. The target returned HTTP 404. An ORCID record has both DOI variants, but its indexed entries are not sufficient to decide which is the published version. Keep A29 unresolved and check the institutional record and venue directly. [Author record listing both identifiers](https://orcid.org/0009-0009-0352-7506)
- **A07 and C-A07-1/2** need a version chronology and scope check. The three Research Square versions and the journal record have changed titles. **C-A14-1** is a separate medRxiv claimant for the JMIR work. Verify its version directly. **A25–A28 and related claimants** need manuscript-versus-supplement screening. **A30–A32 and their claimants** need published-versus-repository and DOI-alias checks. Use the manifest's complete unresolved-ID list for the remaining records.
- **Nine publications** in the screened pool have twelve additional claims. Some are alternate versions of one repository item, not independently authored competing manuscripts. Keep all observations with their anchor and adjudicate the DOI roles before designating the final competing-preprint subset. The two-claimant Paramagpy case is evidence-supported. The JMIR/medRxiv case has an unresolved alternative claimant.
- Exact endpoint bodies and capture hashes are retained. There were **106 HTTP 200**, **one 404**, **four 202**, and **one 203** captures across endpoints and evidence pages. The 202/203 pages did not constitute reliable local evidence-page captures. Their evidence notes identify the publisher or repository source inspected through web access. There are no underlying manuscript PDFs in the snapshot archive. Check the original sources' rights and metadata terms before redistribution.

## Feasibility and claims

The **50–100 verified positive pair** target is plausible with a larger independently checked frame, but unattainable from this batch alone. Even labelling every unresolved row positive would cap the present batch at 41 positives, before deduplicating work dependencies. The frozen scan has substantial additional leads, but its largest prefixes are concentrated and contain supplemental objects, so raw relation counts do not establish the verification yield. A second predeclared collection pass can draw from more servers, venues, publication years and subjects, and from repository-to-publication links outside the arXiv computer-vision pilot. A comparable negative collection must add independent contrast blocks beyond the two here.

This pool supports a diagnostic pilot across computer science, earth sciences, chemistry and health research. Its small counts, purposive controls, overlapping versions and publisher concentrations limit generalisation. It cannot support population precision, a broad missing-relation estimate, or a reliable comparison across fields. Complete the author workbook, approve the candidate set and labels, then run the paired frozen original-versus-masked design in `EXPERIMENT_DESIGN.md`.
