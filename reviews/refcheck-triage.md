# RefChecker triage

Run on 2026-12-23 with RefChecker 3.0.117 on `paper/refs.bib` (44 entries), open databases only, no LLM.
Output: `refcheck.txt` and `refcheck.json` in this folder (the local file path in them was replaced by `paper/refs.bib`).
RefChecker found all 44 entries. It raised 2 errors and 10 warnings, plus 3 notes; none of them points to a made up or wrong reference.

| Entry | RefChecker says | Verdict |
|---|---|---|
| S01 | DOI mismatch: cited `10.52202/079017-2197`, database has the arXiv DOI | Ours is right: we cite the NeurIPS 2024 proceedings DOI; the arXiv DOI is another valid DOI of the same paper. |
| S06 | Error: 2 authors cited, 1 correct | Parser artifact: the entry holds 1 author in the form `Żatuchin, Dmitrij`, which the tool split at the comma. |
| S08 | Venue mismatch (Findings of EMNLP vs EMNLP) and DOI mismatch (arXiv DOI) | Ours is right: the ACL Anthology page `2024.findings-emnlp.703` (opened 2026-12-23) is this paper in Findings of EMNLP 2024. |
| S10 | Published at a venue (COLM 2026) but cited as arXiv | We read arXiv v2 and keep that citation; the venue is now noted in `refs.bib` and `SOURCES.md`. |
| S18 | Year 2026 cited, 2025 found | Ours is right: the arXiv version is from 2025, the EACL 2026 Findings paper we cite is from 2026. |
| S19 | Year 2026 cited, 2025 found; DOI mismatch (arXiv DOI) | Ours is right: ACL 2026 paper with the ACL Anthology DOI; the 2025 date is the arXiv version. |
| S21 | Published at a venue (AISec at CCS) but cited as arXiv | We read arXiv v1 and keep that citation; the AISec 2025 DOI `10.1145/3733799.3762964` (resolves to the ACM page) is now noted. |
| S23 | Error: title mismatch, "Selfand" against "Self- and" | Parser artifact: `refs.bib` has the hyphen and space (`Self- and Other-Labels`); the tool dropped the hyphen and space when it read the entry. |
| S40 | Year 2026 cited, 2025 found | Ours is right: ICLR 2026 paper; 2025 is the arXiv date. |
| S42 | Year 2026 cited, 2025 found | Ours is right: ICST 2026 paper; 2025 is the arXiv date. |

The 3 notes suggest adding arXiv URLs to S01, S08 and S19; those entries already carry the arXiv id in `eprint`.
