# RefChecker: how each warning was handled

Run on 2026-12-19 at 17:54 over `paper/refs.bib` (33 entries), open databases only, no model check.
Report: `reviews/refcheck.txt`, `reviews/refcheck.json`. No entry was flagged as not found.
9 warnings, each below: who is right and what was done.

| id | warning | decision |
|---|---|---|
| S05 | author: database shows the GitHub account `squid-beast`, we give a person's name | ours stands: the name is the author line of the working paper `paper/PAPER.md` in that repository; the account is added in `refs.bib` as a note |
| S06 | title differs from the repository name | ours stands: the title is the heading of the repository README read at commit 9dbf8c8; status in `SOURCES.md` stays "unconfirmed" for the preregistration claim |
| S07 | no warning, but the "Verified URL" is 2 Zenodo records (10.5281/zenodo.18405900, 19257129) | added after the material review: both records are by the same authors under an earlier title (`SlopCodeBench: Measuring Code Erosion Under Iterative Specification Refinement`); we cite the arXiv v2 we read, so the entry stands |
| S08 | published at MSR 2026, cited as arXiv | we cite the arXiv version we read; the venue is added as a note |
| S16 | published at EMNLP per the database, cited as arXiv | same: arXiv version read; venue as given by the database added as a note |
| S18 | published in ACM TOSEM, cited as arXiv | same |
| S19 | published at NAACL 2025, cited as arXiv | same (the arXiv comment says so too) |
| S22 | published at ACL 2024, cited as arXiv | same (the arXiv comment says so too) |
| S29 | year 2019 in the database, 2020 in ours | ours stands: the issue is 25(1), 2020; 2019 is the online first date |
| S30 | venue name longer in ours ("14th ... (CSMR 2010)") | same venue; no change |
