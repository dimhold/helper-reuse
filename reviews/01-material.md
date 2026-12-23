# Material review: `helper-reuse` (step 6)

Reviewer: material critic (a reviewer who did not see the work in progress). Date: 2026-12-20.
Scope: `SOURCES.md`, `paper/refs.bib`, `reviews/refcheck.txt` and `refcheck-notes.md`,
`SEARCH-LOG.md`, `CRITERIA.md`, `src/`, pilot results (`results/p0/summary.json`, `results/p1.json`,
`results/p2-summary.json`, `results/p2/`, `results/cli-settings.json`, `results/context-check.json`)
and, as extra evidence, the first 296 evaluated sessions of stage A (`out/a/eval.jsonl`, local
copy) and the stage A run log (`out/a/runs.jsonl`, 820 sessions at the time of review).
No model was called. Topic code was run locally only to re-render instances and to re-read
session traces (`render.py`, `tracelog.calls`).

What was checked and holds (no item below):
- Hidden tests and mutants are never written to the working folder; `run.py` writes only the
  rendered repository, and `evaluate_runs.py` re-renders `meta` on the server.
- Seeds of P0 (1 to 5), P2 (101 to 103), stage A (1 to 3), stage B (4, 5) and the repeat (6 to 8)
  do not overlap; block order in `stages.py` matches CRITERIA.
- Mutation oracle and run-time recorder: P0 shows 2 500/2 500 on planted calls and 0/655 false
  positives; the mutant changes only the quirk in every family I read (f01, f05, and the
  rendered params of all 20 at seed 1).
- Spec texts state the quirk (all 20 families read at seed 1). Empirically, every D1/D2 session
  of stage A in the evaluated sample (50 of 50, sonnet over all 20 families, haiku over 5) is
  correct without the helper, so the spec wording is sufficient. Conv texts do not state the
  quirk (but see m3).
- CRITERIA was committed in 2 commits before the first model call (the commit that ran P2);
  the in-place edit in the second commit predates any data.
- CLI version (2.1.353), `permissionMode` and the model in `system/init` are constant over all
  820 stage A sessions so far; no timeout, CLI error or model mismatch.

---

### B1. Stage A at baseline D0 sits at the ceiling: 8 of 9 primary contrasts cannot test their hypotheses, and the decision rule will call them "refuted"
- Where: `CRITERIA.md`, Plan (P2 rule "if pooled reuse is 0.1 or less at D1, the baseline becomes D0"), Analysis (decision rule); `results/baseline.json`; `src/analyze.py` `verdict()`; `src/stages.py` `stage_b_conds()`
- Observed: P2 gave reuse 29/29 (valid) at D0 and 0/60 at D1 and D2, so the baseline became D0. In the 296 evaluated stage A sessions the picture repeats exactly: reuse 1.0 in base, N1, S1, Z1, H1, H2, H3, H3task, T1 and C for both evaluated models (one S1 session is a harness `no_solution`), and 0.0 at D1 and D2. At D0 the helper sits in the very file the task tells the agent to edit (`render.py`: task text "In `{feature_path}`, add ..."; `helper_path = feature_path` for D0), so the agent reads it in every session. Stage B crosses only D × H(H0, H1, H2) × Z; it has no N1, S1, H3 or T1 level, and it is exploratory by CRITERIA.
- Evidence: `analyze.py` `verdict()`: with every paired difference 0, the estimate is 0, the bootstrap interval is [0, 0], the sign-flip p is 1, and `hi < 0.10` returns "refuted". So H2 (name), H3 (docstring), H4 (size and decoys), H5 (all 3 hints) and H8 (task type) will be declared refuted. For H5 and H8 (predicted increase) this is impossible to observe at a baseline of 1.0: the verdict is a pure ceiling artefact. For H2, H3, H4 (predicted decrease) a drop was possible, so "no drop" is a real result, but only for the case "the helper is in the file the agent was told to edit"; CRITERIA states H2 to H4 without that restriction. The ceiling control C, run only at D0, cannot fail, so the check "C below 0.9 means the task design is suspect" is never exercised where it matters (D1, D2). The repeat (base D0, D2, N1, H1) inherits the same problem for N1 and H1. H7 is undefined at D0 (no non-reuse sessions).
- Why it matters: the central question ("what decides whether Claude Code calls the helper": name, docstring, size, hint, task type) is not answered by stage A; only H1 (distance, D0 against D1/D2) gets a real test, and even there "sibling > deep" cannot be told apart (both 0). A "refuted" verdict on H2 to H5 and H8 would be a ceiling artefact presented as a finding.
- Action: before analysing stage A, add a dated section to CRITERIA (stating that it is written after P2 and after part of stage A was seen) that (a) adds a ceiling/floor rule: a contrast that predicts an increase while the baseline share is ≥ 0.95 (or a decrease while it is ≤ 0.05) is reported as "not testable at this baseline", never "refuted"; apply it in `verdict()`; (b) restricts the verdicts on H1 to H4 from stage A to "when the helper is in the edited file" (and H1 to D0 against D1/D2 only); (c) for the central claims, pre-registers a small pilot P3 (2 models, the 5 P2 families, 3 seeds) of candidate non-degenerate baselines, for example D1 with T1 (conv), D1 with H3, and C at D1, and then a stage A' at the baseline that P3 puts nearest 0.5, with the variations N1, S1, Z1, H1, H2, H3, T. If no new stage is run, the paper must say that H2 to H5 and H8 were not tested. Consider asking the author whether to pause the remaining ~2 000 stage A sessions of conditions other than base, D1, D2 and C, which so far add no information.
- **Fixed:** `CRITERIA.md`, dated section 2026-12-20: (a) the ceiling and floor rule, applied in `src/analyze.py` `verdict()` ("not testable at this baseline"); (b) the scope of stage A, also written into `analysis.json` (`scope`); (c) pilot P3 (D1 with T1, D1 with H1, D1 with H2; haiku and sonnet; the 5 P2 families; seeds 111 to 113) with a rule for the baseline B' of a new stage A' (`src/stages.py` stages `p3` and `a2`, `src/analyze_p3.py`, contrasts of A' in `analyze.py`), and the repeat moved to follow A'.
- **Disagree (in part):** stage A is not paused. It is the registered design, it costs only the subscription, and with 4 models it shows how far the ceiling at D0 holds (a fall was possible for H2 to H4, so "no fall" with the helper in the named file is a result). The level with an existing call site (M6) is not added to P3: it is named as the main limitation.


### B2. The trace classifier marks sessions "read_rewrote" when the agent never opened the helper's file; every "read_rewrote" so far is false
- Where: `src/tracelog.py` `measures()` (`soft`, `strict`, `body_lines`, `first_edit`); `CRITERIA.md`, Trace measures and Failure kind; the work log of 2026-12-19 21:30; README "What we add"
- Observed: CRITERIA defines found_strict as "a Read, or a Bash cat/sed/head/less **of the helper's file**, covers at least 1 line of the helper's body". The code never checks which file was read: any Read or any Bash command matching `cat|head|sed…` whose output contains any helper body line of 8+ characters counts. Many body lines are generic Python (`continue`, `return 0`, `return 1`, `return -1`, `total = 0`, `parts = []`, `return text`, `return slug`, `if score >= 85:`, `return "A"` …; 17 of 20 families have such lines at seed 1). The helper name is matched as a substring of any tool output (`name in out`), so `_check_digit` or an agent's own `format_duration` counts as "found".
- Evidence: re-reading the traces with `tracelog.calls()`: all 4 P2 sessions labelled `read_rewrote` (`p2-sonnet-business_days-s101-D1`, `-s101-D2`, `-s102-D1`, `-s102-D2`) and both in stage A (`a-sonnet-business_days-s1-D1`, `-D2`) read only the feature module. The only "hit" is the line `continue` in the error output of a **denied** Bash call, `cd … && cat >> service.py <<'EOF' … EOF`, which echoes the agent's own code; `cat` matches `READ_CMD`, so strict is set. Because Bash writes are not in `EDIT_TOOLS`, this happens "before the first edit" too. The true P2 split is not_found 60/60, not 56 + 4.
- Why it matters: the split "did not find" against "found and rewrote" (H7) is one of the 4 contributions in README; with this classifier the "read_rewrote" share is inflated by the agent's own output, and the bias is larger for telling names (N0) than for opaque ones (N1), for families with generic lines, and for sessions that verify by `cat`/`tail` after writing, so it confounds H7 with name, family and model style.
- Action: implement the CRITERIA definition: found_strict only for Read (or Bash read commands) whose path resolves to the helper's file and whose output contains a body line; ignore outputs of calls with `is_error` (denied commands echo their input); treat Bash writes (`>`, `>>`, heredoc, `tee`, `sed -i`) as edits for `first_edit`; for found_soft match the name with word boundaries and only in outputs of read/search tools, excluding text the agent itself wrote earlier in the session; use only helper-specific body lines (for example lines with the quirk literal, or at least 2 distinct lines). Add planted traces to a test (own copy then `cat`; denied heredoc; own function with the helper's name) and retrace P2 and stage A with `--retrace` (no new sessions). Correct the LOG entry.
- **Fixed:** `src/tracelog.py` now follows the CRITERIA definition: found_strict needs a Read (or a Bash read command) of the helper's own file; outputs of refused calls are skipped; text the agent wrote earlier in the session is not evidence; only distinctive body lines count (not generic control flow, not docstring text, not lines that occur in other files of the starting repository); the name matches as a whole word; shell writes (`>`, `>>`, heredoc, `tee`, `sed -i`) count as edits; `ls`/`tree` are `listed`, not `searched`. Planted traces in `src/tests/test_tracelog.py` (9 cases, including a denied heredoc, an own copy read back with `cat`, and a name inside another identifier) pass. P2 and stage A are evaluated again on the server; the LOG entry of 2026-12-19 21:30 is corrected by a new entry (the log is append only).


### M1. The own_function check skips any new function that has the helper's name, and the "name rule" is not the RepoReuse rule it claims to be
- Where: `src/evaluate.py` line 385 (`others = [... if f[1] != meta["fn"] and f[1] != meta["helper_name"]]`), `name_rule()`; `CRITERIA.md`, Call edge ("the rule of RepoReuse, `evalkit/reuse.py`"); `src/p0.py` lines 152-171; `SOURCES.md` S03
- Observed: (1) A function the agent adds under the helper's own name (plausible at D1/D2 with telling names such as `format_duration`, `check_digit`, `order_ref`, `version_cmp`) is excluded from the Hypothesis and jscpd checks and falls to `own_inline`. The filter was presumably meant to skip the helper itself, which is better identified by (path, name). (2) RepoReuse `evalkit/reuse.py` (commit b71ff27, read through the GitHub API) resolves import aliases (`_Bindings.visit_ImportFrom` maps `alias.asname` to the original name) and does not count names bound locally (a local redefinition under the same name maps to `None`). `evaluate.name_rule()` does neither. So P0's "name_rule_recall_alias 100/500" is a property of this reimplementation, not of RepoReuse, contrary to `p0.py` line 204 and the LOG ("так и задумано у них"); and a same-name local copy, or an import of the Z1 stale decoy (which has exactly the helper's name), counts as a name-rule call edge. (3) P0 never plants a copy under the helper's name (all copies are `_copy`) or a stale-decoy import under its own name (`as _old`), so neither case was calibrated.
- Evidence: code lines cited; `gh api repos/OpenDCAI/RepoReuse/contents/evalkit/reuse.py?ref=b71ff27`; the paper itself (arXiv:2609.35357 v1, Section 3.3.2) says "a local redefinition under the same name does not count".
- Why it matters: own_function share (a secondary outcome) is biased toward own_inline under N0; the oracle agreement statistic in Z1 will show disagreements that come from the reimplementation, not from the outcome.
- Action: filter by (helper_path, helper_name); either vendor RepoReuse `resolve_uses` (Apache-2.0, with attribution) or rename the check "name match" and drop "the rule of RepoReuse" from CRITERIA (dated section) and SOURCES S03; add the 2 missing plants to P0 and rerun the P0 check for them.
- **Fixed:** the RepoReuse function is vendored unmodified (`src/vendor/reporeuse_reuse.py`, Apache-2.0, licence copied) and `evaluate.name_rule()` calls it on the changed units of each file joined into one source; the copy check excludes the helper by (file, name) only; P0 has 2 new plants, `copy_samename` (a copy under the helper's name in the feature file, which must be own_function and must not count for the name rule) and `stale_samename` (the stale decoy imported under its own name). P0 is run again in full with the new code (`out/p0b`).


### M2. H6 and the Holm family are not well defined on these data
- Where: `src/h6.R`; `src/analyze.py` (`ps["H6"]` only if `h6.json` exists); `CRITERIA.md`, Analysis
- Observed: outcomes are deterministic by condition (1.0 at D0 conditions, 0.0 at D1/D2), so `glmer(reuse ~ cond_name + model + …)` faces complete separation: condition coefficients diverge, the fit is singular, and the LRT for model compares 2 degenerate fits. The script records `singular_m1` and warnings but the p value still enters Holm. Holm runs over 9 or 10 hypotheses depending on whether `h6.json` was present at the time `analyze.py` ran. The decision rule ("refuted: interval excludes 10 points in the predicted direction") has no meaning for H6, which predicts no direction.
- Evidence: shares in `results/p2-summary.json` and in the stage A sample (above).
- Why it matters: the H6 p value can be numerically arbitrary and still shift the Holm adjustment of all 9 contrasts.
- Action: dated CRITERIA section: fit H6 only on conditions that are not at 0 or 1 for every model, or use a bias-reduced (Firth) or exact conditional logistic test, report separation diagnostics; fix the Holm family at 10 and fail loudly if `h6.json` is missing; write a verdict rule for H6 (for example "differs" if Holm p < 0.05, "no evidence of a difference larger than X points" if all pairwise model intervals lie within ±X).
- **Fixed:** H6 is Cochran's Q over blocks with a valid session of every model, with a permutation p (`analyze.cochran_q`); the Holm family is fixed at the 9 contrasts and H6, and the analysis stops if a member is missing; H6 verdict rule written in CRITERIA (dated section) and coded in `h6_verdict()`, with pairwise model differences. `h6.R` stays as a secondary report with its separation diagnostics.


### M3. Rules changed after data are only in the LOG, not in CRITERIA
- Where: `CRITERIA.md` header ("Changes after that are added at the end as dated sections"); the work log of 2026-12-19 21:30, 22:40, 23:30 and 2026-12-20 00:10, 00:50; `src/evaluate_runs.py` `trace_fields()`
- Observed: after P2 data: new invalid class `harness_denied`; `escape` split into `escape`, `escape_try`, `outside_ref_written`; the escape regex changed after stage A sessions were seen; jscpd invocation changed (`--min-lines 1 --min-tokens 10 --min-nodes 5`, docstrings stripped) after P2; the p value test (sign flip over family sums) chosen after s1-sonnet data; `ext_imports` added. None is in CRITERIA as a dated section. `harness_denied` invalidates a session only if the outcome is `no_solution`, so it can only remove non-reuse sessions.
- Evidence: CRITERIA has no dated section; `trace_fields()` code.
- Why it matters: the reader cannot see from CRITERIA which rules were fixed before data; the one-sided exclusion slightly favours reuse (1 session in P2, 1 in the stage A sample).
- Action: add a dated "Changes after data" section listing each change, the data seen when it was made, and its effect; report the primary contrasts with and without `harness_denied` exclusions.
- **Fixed:** `CRITERIA.md`, dated section 2026-12-20, table "Rules fixed after data", one line per change with the data seen and the effect; `analysis.json` carries `sensitivity_harness_denied_kept` (primary contrasts with harness_denied sessions kept as no_solution).


### M4. The CRITERIA stop on a CLI version change is not implemented
- Where: `CRITERIA.md`, Running a session ("the run stops if the version changes inside a stage"); `src/run.py` (version only recorded, line 147); `results/context-check.json` (account settings carry `autoUpdatesChannel`)
- Observed: `run.py` stops on limit, auth error and model mismatch, not on a version change. The account settings enable auto-updates, and stage A will run for days.
- Evidence: all 820 stage A sessions so far report 2.1.353, so no harm yet.
- Why it matters: a silent update mid-stage changes the system prompt and tools (the LOG itself notes default tool changes across versions), which would confound later blocks (opus, fable, later seeds) with the CLI version.
- Action: stop in `run.py` when `rec["version"]` differs from the stage's first version; pin or disable auto-update for the run; recheck the 820 sessions (done here: constant).
- **Fixed:** `src/run.py` stops when the CLI version differs from the first version recorded in the stage, and sets `DISABLE_AUTOUPDATER=1` for every session. The running stage A process started before this change, so until its next start the version is checked in `runs.jsonl` at every sync; all sessions so far report 2.1.353.


### M5. The permission harness denies calls far more often in D1/D2 sessions, and denials alter traces
- Where: `results/cli-settings.json` (`acceptEdits`, allowed Bash list); `results/p2-summary.json` (`denied_calls: 23`); `out/a/eval.jsonl`
- Observed: denials (mostly sonnet writing with `cat >> file <<'EOF'`) are concentrated where the agent writes its own code: P2 18 of 23 denied sessions are D1/D2; stage A sample: sonnet D1 13/20 and D2 14/20 against base 5/20, H1 1/20, H3 1/20. After a denial the agent repeats the write with Edit.
- Evidence: counts above from `trace.denied`.
- Why it matters: the harness is not "the tool as shipped" (CRITERIA, Flags); denials cost turns and add tool output (which already corrupts the trace measures, B2); since denial rates differ by condition, any trace or cost comparison between conditions is partly a harness comparison.
- Action: report denial counts per condition and model next to every trace and cost measure; consider allowing shell redirection inside the working folder for stage B and the repeat (a change to log as a dated section), or state the limitation.
- **Fixed:** denial counts per condition and per model are in `analysis.json` (`denied_sessions`, `denied_sessions_by_model`) next to the trace and cost measures.
- **Disagree:** the permission settings are not widened for stage B or the repeat. Changing the harness between stages would confound stage comparisons; the settings stay as fixed by P1 for all stages, and the uneven denials are stated as a limitation of the trace and cost comparisons (not of reuse, which the mutation oracle decides on the final repository).


### M6. The D0/D1 contrast measures "is the helper in the file named in the task", with no route to discovery at D1
- Where: `src/render.py` (task names `feature_path`; filler has no imports or calls of the helper; `CRITERIA.md` "number of existing calls held at 0" per LOG 15:20)
- Observed: in D1/D2 sessions the agent makes 2 to 5 tool calls, reads only the feature module, and never searches by content; in 9 of 24 sonnet D1 sessions of the stage A sample it ran `ls <pkg>` and saw the sibling module's file name, then did not open it. Spec tasks give no reason to look.
- Evidence: `results/p2/eval.jsonl` `trace.n_calls`; stage A traces.
- Why it matters: H1's effect (−1.0) is close to a definitional consequence of the design (spec task + named target file + 0 call sites). It is a real and useful result, but it must not be read as "distance" in general: real repositories have call sites and imports pointing at helpers (the precedent factor of Zhu et al.).
- Action: phrase H1's result with these conditions in the abstract and FINDINGS; if P3 (B1) is run, include a level with 1 existing call site of the helper in another module, or name it as the main limitation.
- **Fixed (in the plan for the text):** the abstract and FINDINGS will state the H1 result with its conditions (spec task, named target file, no existing call sites). A level with an existing call site is not added now; it is named as the main limitation and as the next experiment.


### M7. Forward citations of the closest work were not searched; one relevant preprint is missing
- Where: `SEARCH-LOG.md` R1 and Hand search ("Forward citations of all 7 closest works"); README Prior work, Instruction files
- Observed: the 7 works whose citations were searched do not include Zhu et al. (arXiv:2610.38244), the work README names as closest. OpenAlex (`filter=referenced_works:W7224807724`, 2026-12-20) returns 2 citing works: Mettu A. (2026), "Because: preregistered randomized tests of what makes a coding agent follow its instructions", Zenodo, DOI 10.5281/zenodo.23896685 (v2, 2026-11-02, CC BY 4.0): Claude Code, 4 preregistered randomized studies of instruction-file advice (giving a reason, MUST, rule placement; skill listing budget), outcomes decided by code, no wording factor survived correction; and the survey arXiv:2612.21569. Semantic Scholar returns 0 citations for both Zhu and RepoReuse. RepoReuse forward citations: still only the survey (OpenAlex `cited_by_count` 1). Repeating 4 arXiv API queries from R1/R3 (`abs:"existing functions" AND abs:"coding agent"`, `abs:reuse AND abs:"coding agents" AND abs:duplicat*`, `abs:"helper function" AND (abs:agent OR abs:agents)`, `abs:"Claude Code" AND (duplicate OR duplication OR reimplement OR reuse)`) and one extended web search found nothing else new.
- Why it matters: Mettu is the closest controlled test of `CLAUDE.md` wording in Claude Code and bears on H5 (hint texts) and on the claim "no controlled effect of a CLAUDE.md hint"; it does not measure reuse, so novelty stands.
- Action: add the Zhu forward-citation search to SEARCH-LOG, add Mettu (2026) to SOURCES (read the paper first) and to Prior work, Instruction files.
- **Fixed:** the Zhu forward-citation search is in `SEARCH-LOG.md` (Hand search, 2026-12-20); Mettu (2026) was read (Zenodo PDF, version 2) and added as S34 to `SOURCES.md` and to README, Prior work, Instruction files. Novelty stands.


### M8. "Deterministic from the code" is not checked, and SOURCES promises checksums that do not exist
- Where: `SOURCES.md`, Data ("sha256: per session in results/<stage>/"; "not stored: deterministic from the code"); `src/run.py`; `src/evaluate_runs.py`
- Observed: sessions are rendered on the laptop (Python 3.10.11) and re-rendered for evaluation on the server (Python 3.12.3); `runs.jsonl` stores no hash of the rendered tree, and `results/p2/*.jsonl` contain no sha256 field.
- Evidence: `grep -c sha results/p2/runs.jsonl results/p2/eval.jsonl` gives 0 and 0.
- Why it matters: a silent difference in `random` behaviour or in a family between the two renders would evaluate a session against the wrong hidden tests; nothing would flag it except odd outcomes.
- Action: store sha256 of the rendered file set per session in `runs.jsonl` (for finished sessions it can be recomputed now on the laptop) and assert equality in `evaluate_runs.py`; fix the Data table.
- **Fixed:** `render.render_sha()`; `run.py` stores `render_sha` per session from now on; `src/render_sha.py` computed it on the laptop for the 1 036 stage A and 90 P2 sessions already run (`out/<stage>/render-sha.json`); `evaluate_runs.py` refuses to evaluate a session whose server render differs. `SOURCES.md` Data table corrected (logs: no checksum until they are archived).


### M9. CRITERIA cites 2 sources for things they do not say; SOURCES statuses lag behind README
- Where: `CRITERIA.md` lines 12-13 and 62-64; `SOURCES.md` S01, S06, S15, S17
- Observed and evidence (all opened 2026-12-20):
  - S01 (arXiv HTML v1): 347/360 and 13/360 are "pooled over six pairs and four agents" (Section 4.3, RQ2; Introduction), 2 of them in Codex CLI. CRITERIA still says "in Claude Code". The SOURCES row places 347/360 in "Abstract and Section 4.4"; the abstract gives only 96% and 4%, and 347/360 is in Section 4.3 and the Introduction (13/360 in the Introduction and 4.4). The rule-delivery quote ("with every cell at the ceiling the data cannot show equivalence", Section 4.5) and the confound quote (Section 5) are correct. README now states the pooling correctly, so the remaining error is only in CRITERIA.
  - S15 (arXiv HTML v1): adherence is at ceiling, 39/39 over 3 tiers (Appendix M); the paper makes no claim that adherence did not rise with model size. CRITERIA H6 cites it for that. S25 (McMillan, PDF via `pdftotext`, Section 5.6 line "sits 12.8 percentage points below Sonnet 4.6", and "the data go the other way") is correct, with the author's warning that it is a single contrast.
  - S06 (GitHub API): confirmed, `prereg/` arrived in commit 424a607 with the data; in addition, the next commit 9dbf8c8 one minute later edited `prereg/G1_FULL.md` ("Quote the registered decision rule verbatim").
  - S17: README now says "code understanding"; the "unconfirmed" reason no longer applies to README.
- Why it matters: a frozen CRITERIA that misquotes its prior will be quoted in the paper's Methods.
- Action: add a dated erratum section to CRITERIA for both points; fix the S01 locator; add the 9dbf8c8 fact to S06; move S01 and S17 to "checked" with a note that the discrepancy was resolved in README (and for S01 by the erratum).
- **Fixed:** errata in `CRITERIA.md` (dated section 2026-12-20) for both points; `SOURCES.md`: S01 locator corrected and status checked, S06 commit 9dbf8c8 fact added (status stays unconfirmed), S15 note on what is not taken, S17 checked.


### m1. `searched` counts `ls`
- Where: `src/tracelog.py` `SEARCH_CMD`; CRITERIA "searched: Grep, Glob or a Bash search command"
- Observed: `ls`, `dir`, `tree` count as search; the 9 sonnet D1 "searched" sessions above are `ls <pkg> && cat <feature>`.
- Action: report "listed" separately from content search (grep/rg/find -name/Grep/Glob).
- **Fixed:** `tracelog.py` reports `listed` apart from `searched`; `analysis.json` adds `listed_before_edit`.


### m2. own_function against own_inline measures code style, not duplication
- Where: CRITERIA outcomes 6 and 7; `evaluate.py` `classify()`
- Observed: under spec tasks every correct non-reuse session duplicates the rule; own_function only says the agent factored it into a separate function; nested functions and methods are not checked at all (`new_functions` looks at top-level defs only).
- Action: in the paper, define "duplicate of the rule" as non-reuse and correct; keep own_function as a style measure; check nested defs too.
- **Fixed:** functions nested in new code are checked as copies by jscpd (they cannot be imported for the Hypothesis check); the paper will define a duplicate of the rule as "correct and not reuse" and treat own_function as a measure of style.


### m3. Some conv quirks equal the folk default
- Where: `src/families/*` `draw()`; CRITERIA Terms ("only code that behaves like the helper passes")
- Observed: e.g. weekend Saturday and Sunday (1 of 4 draws, f05), 8 working hours (1 of 4, f01), rounding step 1.0 (f13, drawn at seed 1). A conv session can guess the default and pass, though holidays and other parts may still fail.
- Action: for each instance, run a "folk default" implementation against the conv hidden tests and report which instances it passes; read "correct" for T1 with that list.
- **Fixed:** `results/folk-defaults.json` lists, for 4 families, a quirk that has one common default (judgment written after data, stated in the file); `analysis.json` reports T1 correctness without those instances and lists them.


### m4. RefChecker notes
- Where: `reviews/refcheck-notes.md`, `reviews/refcheck.txt`
- Observed: all 9 warnings are answered. Not discussed: for S07 RefChecker's "Verified URL" is the Zenodo DOIs 10.5281/zenodo.18405900 and 19257129, i.e. it matched the entry to the Zenodo record that SOURCES says is another work. The notes say the run was on 2026-12-20; the log shows 2026-12-19 17:54.
- Action: one line on S07 in the notes; fix the date.
- **Fixed:** `reviews/refcheck-notes.md`: run date corrected to 2026-12-19 17:54; S07 row added (the Zenodo records are the same authors' earlier version under another title; the arXiv v2 we read stands).


### m5. Small inconsistencies in the record
- LOG 2026-12-20 01:40 says 4 unconfirmed sources; SOURCES has 3 (S01, S06, S17).
- The local `out/a/eval.jsonl` (296 rows) still has the 2 false escapes that the LOG says were fixed by `--retrace` on the server; sync before any local analysis.
- `system/init` lists 8 built-in plugins (`cc-plugin-agents-md`, `cc-plugin-flag-gate`, …) and the effort level is not recorded; list both in Reproducibility.
- **Fixed:** the LOG count (4 unconfirmed) is corrected in a new LOG entry: SOURCES had 3 then, and has 1 now (S06) besides those still marked; analysis uses only the server evaluation made after the fixes; builtin plugins and the effort level are listed in the tools table of `SOURCES.md`.

---

## Sources opened by the reviewer (2026-12-20)

| id | how | result |
|---|---|---|
| S01 | arXiv abs and HTML v1 | facts hold; pooled over 4 agents; locator of 347/360 is Section 4.3 and Introduction (M9) |
| S02 | arXiv abs and HTML v1 | holds (harnesses, models, no Claude, 83.6/35.4, 13.8 to 50.8, 30.0 to 67.8, A.3, "Work In Progress" footnote) |
| S03 | GitHub API, `evalkit/reuse.py` at b71ff27; licence Apache-2.0 | docstring quoted correctly; the rule also resolves aliases and excludes local bindings (M1) |
| S04 | arXiv abs | abstract claim holds (appendices not checked) |
| S05 | GitHub API, `paper/PAPER.md` at 6d3e878 | holds (Haiku 5.5, 30 tasks, 0.72 to 0.65, p = 0.625, E02 failed, "no evidence") |
| S06 | GitHub API, commits 424a607 and 9dbf8c8; README | holds; extra fact in M9; no licence (404) |
| S10 | arXiv HTML v3 | holds (Table 4 row quoted verbatim; rubric asks about reuse) |
| S15 | arXiv HTML v1 | holds as written in SOURCES; CRITERIA's use for H6 does not (M9) |
| S17 | arXiv abs | code understanding only; README already fixed |
| S19 | arXiv HTML v4 | Table values hold (62.67 to 56.38; 56.67 to 50.74) |
| S20 | arXiv abs | holds (17 samples, 15/17, 13/17, submitted to IST) |
| S25 | arXiv PDF, `pdftotext` | holds (1 650 sessions; Section 5.6, 12.8 points) |
| S28 | arXiv abs | holds (40 projects, 320 runs, 90.1%) |
| S29 | author PDF, `pdftotext` | holds ("46% of the participants vote that they were not aware of that method", library reuse group) |
| S30 | author PDF, `pdftotext` | holds (109 implementations, "cannot identify more than 1%") |

15 of 33 opened, including all 3 with status "unconfirmed". All links are live.

## Blockers
- **B1.** Stage A at baseline D0 is at the ceiling; H5 and H8 cannot be tested there, H2 to H4 only in the narrow case "helper in the edited file", yet `verdict()` will return a general "refuted" for all of them. Needs a dated CRITERIA rule for ceiling contrasts and either a non-degenerate stage (pilot P3, then A') or narrowed claims, decided before stage A is analysed and before stage B starts.
- **B2.** `tracelog.py` found_soft/found_strict do not follow CRITERIA and produce false "read_rewrote" (6 of 6 so far); fix and retrace P2 and stage A before any H7 number.