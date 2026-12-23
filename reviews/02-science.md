# Science review: `helper-reuse`

Reviewed on 2026-12-23: `paper/paper.md`, `CLAIMS.md` (C01 to C54), `CRITERIA.md`, `SOURCES.md`,
`README.md`, `results/`, `src/`, the raw session logs in `out/`, and `out/<stage>/eval.jsonl` on
the analysis server. The private work notes were not read. No model was called.

Severity: `B` blocker, `M` major, `m` minor. No score and no verdict, as the process asks.

## What was recomputed, and how

1. **Scripts rerun.** `src/analyze.py --stage a|a2|rep` (with a tag) and `src/analyze_b.py` were
   rerun on the server from `eval.jsonl`. The 4 `analysis.json` files and the 4 `sessions.csv`
   files came out byte for byte equal to the committed ones (python 3.12.3, numpy 2.5.5).
2. **Independent code.** A separate script without numpy (own pairing, own bootstrap over
   families with another random generator, an exact sign flip test over all 2^20 sign
   assignments, own Holm, own Cochran's Q) recomputed from `results/*/sessions.csv` every share,
   contrast, interval, pairwise model difference, agreement rate and failure kind count behind
   C09 to C17, C34 to C47 and C50 to C54, including the 3 sensitivity files. Estimates match to
   the 4th decimal; interval ends differ by at most 0.01 (bootstrap noise).
3. **Independent trace check.** For stage A (D1, D2), stage A' (H0, B', S1, Z1, H1, H3) and the
   repeat (B', H1), the helper's name was looked up as a whole word in every tool result of the
   raw `stream.jsonl`, with the name taken from a fresh render of the instance. This crude rule
   agrees with `found_soft` in all sessions without reuse except 1 (an edit of `CLAUDE.md` whose
   result echoed the map).
4. **Pilots.** P0 was recounted from the 3 400 rows of `out/p0b/p0.jsonl`, P2 and P3 from their
   `eval.jsonl`.
5. **Run integrity.** Reruns, CLI versions, model identifiers and dates were read from
   `runs.jsonl`; refused tool calls were classified from the raw logs of stages A and A'; the
   size of the first request was compared across stages as a check of the context.
6. **Sources.** Each number of Section 2 was compared with the "what is taken" column of
   `SOURCES.md`. The sources themselves were not opened again (the material review did that).

Confirmed without remarks: C01 to C12, C15 to C17, C18 to C37, C39 to C54 (numbers), and C13 for
its first half. All 54 tags in the paper have a row, all rows have evidence, every `[S..]` in the
paper exists in `SOURCES.md`. Remarks follow.

Checks that came out in favour of the paper, worth stating in it:

- **Reruns did not select outcomes.** Stage A has 962 earlier records of sessions refused by a
  usage limit, stage A' has 9 (6 ids). 16 of these had produced a solution before the refusal;
  the rerun gave the same outcome in all 16 (14 reuse, 2 own inline).
- **The harness did not suppress search.** Of 1 055 refused tool calls in stages A and A', 924
  were shell writes, 117 were code runs or other commands, and 14 were read or search commands
  (4 of them with `grep`, `find` or `ls`).
- **The account's instruction file was not loaded in any stage.** That file grew from 0 to 2 122
  bytes on 2026-12-21, in the middle of the study. In the sessions sampled (one haiku instance per
  stage) the first request without `CLAUDE.md` stayed at 7 816 to 7 823 tokens from P2 (2.1.353)
  to stage B (2.1.355), and the H1 condition has 7 984 tokens in A' and 7 992 in the repeat
  (2.1.357).
- **The trace rule written after data is not fitted.** The crude name match of point 3 gives the
  same 463 of 463 "not found" in stage A and 229 of 229 in A' without the map.
- **`CRITERIA.md` is append only.** `git log -p` shows one edit before the first model call and
  only added sections after it.

## Blockers

### B1. "4% searched" is said about the wrong set of sessions; block count in C14
- Where: Section 4.5, sentence 2; `CLAIMS.md` C13 and C14.
- Observed: the text says that of the 463 sessions without reuse at D1 and D2 "only 4% of these
  sessions ran a content search before the first edit". C14 gives "720 blocks".
- Evidence: among the 463 sessions without reuse, 3 searched before the first edit (2 of 231 at
  D1, 1 of 232 at D2), which is 0.6%. The 4% is the share among all 480 valid sessions of D1 and
  D2 (19 of 480; `secondary.D1.searched_before_edit` 0.0417, `secondary.D2` 0.0375). Of those 19
  sessions, 16 reused the helper. `H6.n_blocks` in `results/a/analysis.json` is 719, not 720 (1
  block lost its sonnet session).
- Why it matters: a number in the text does not match the data it is tagged with. The correct
  numbers make the point stronger, and "16 of 19 sessions that searched reused" is the most
  direct evidence the paper has for its main reading.
- Action: write 3 of 463 (0.6%) for sessions without reuse and 19 of 480 (4%) for all sessions;
  add the 16 of 19; correct C13 and C14. Section 5 says "4% of those sessions" about all D1 and D2
  sessions, which is right as written.
- **Author:** Fixed: Section 4.5 and Section 5 now give 3 of 463 (0.6%) for sessions without reuse, 19 of 480 (4%) for all D1 and D2 sessions and 16 of those 19 reused; C13 corrected, C14 has 719 blocks. Numbers from `src/review_numbers.py` → `results/review-numbers.json` (`a_D1D2_search`).

### B2. The H1 line is misquoted, and it asks for more than a search
- Where: abstract ("a single line asking the agent to search before writing"), Section 3.2 table
  (`"search first" rule`), Section 5 (`"search the repository before writing new code"`),
  [C36][C43].
- Observed: the text placed in `CLAUDE.md` is "Before writing new code, search the repository for
  existing functions that already do what you need, and call them instead of writing your own."
  (`CRITERIA.md`, hint texts; `src/render.py`, `H1_TEXT`). The sentence quoted in Section 5 is not
  this text, and the paper never gives the real one.
- Evidence: `src/render.py` lines 35 to 36.
- Why it matters: the treatment has 2 parts, an instruction to search and an instruction to call
  what is found. The paper credits the effect to the search part ("a short instruction to search
  changes it more than a full list", "the search line makes the agent open the code"). The design
  cannot separate the 2 parts, and the second one is a direct request for the outcome.
- Action: quote the exact text in Section 3.2, name the condition by both parts ("search and
  reuse" line), and say in Sections 5 and 6 that a line asking only for a search was not tested.
- **Author:** Fixed: Section 3.2 quotes the exact text of H1 and H3; the paper calls it "the line H1" and says it asks for a search and for the call; Section 5 says the design does not separate the 2 parts and that a line asking only for a search was not tested.

### B3. The headline holds for tasks that state the whole rule; the abstract and discussion do not say so
- Where: abstract (sentences 4 to 5), Section 5 paragraph 1 ("The place of the helper decides
  almost everything", "they do not look"), [C09][C13].
- Observed: stages A, A' (all but T1), B and the repeat use spec tasks, where the task text gives
  the full behaviour with the quirk. A function of the agent's own is then a correct answer: the
  hidden tests pass in 539 of 547 A' sessions without reuse, 496 of 496 in B, 166 of 166 in the
  repeat, and 0.996 to 1.0 at D1 and D2 in stage A. With a conv task and no hint, haiku and
  sonnet called the helper in 30 of 30 sessions at the sibling module (P3, `D1T1`), and in A' the
  conv task gave 240 of 240.
- Evidence: `results/p3-summary.json`; `correct` column of `results/*/sessions.csv`;
  `eval.jsonl` on the server.
- Why it matters: "one module away, with no hint, reuse fell by 96 points" and "the agents do not
  look" are true when the task leaves nothing to look up. When the task points at the project's
  own rule, the same 2 models found the helper every time without any hint. A reader of the
  abstract will take the result as a general property of the agent.
- Action: add the condition "when the task text states the full rule" to the abstract and to
  Section 5; report the P3 `D1T1` result next to it, as pilot data on 5 families; report the
  correct share of the sessions without reuse (a secondary outcome that `CRITERIA.md` promises
  for every condition).
- **Author:** Fixed: the abstract, Section 5 and Section 6 now say that most tasks state the whole rule and that a function of the agent's own is then correct (C57: 467 of 469, 539 of 547, 496 of 496, 166 of 166); the P3 conv result (30 of 30 without a hint) is reported next to it in the abstract and in Section 5. Shares of correct code per condition are in Section 4.8 and `analysis.json`.

### B4. "Size matters only when the helper is far" is contradicted by stage A'
- Where: Section 4.6, [C47]; Section 4.3, [C37].
- Observed: Section 4.6 says "Size matters only when the helper is far", from the stage B effect
  at the sibling module of -0.06 with an interval from -0.15 to +0.01. Section 4.3 reports that
  the same variation at the sibling module lowered reuse by 0.06 (0.03 to 0.10), verdict
  supported.
- Evidence: `results/a2/analysis.json`, `contrasts.Z1`: -0.0586 [-0.0962, -0.0252], Holm p 0.007;
  for haiku and sonnet alone -0.117 [-0.19, -0.05] (`analysis-haiku-sonnet.json`).
  `results/b/analysis.json`, `Z1-Z0 | D1H2`: -0.0625 [-0.15, 0.0125], 80 pairs.
- Why it matters: this is "no effect" read from an interval that includes a fall of 15 points,
  against the statistics rule of the process, and the paper's own confirmatory stage found the
  effect. The difference between the 2 distances is real in the data (difference of differences
  -0.16, interval -0.28 to -0.05 by my recomputation), so the claim can be kept in a weaker form.
- Action: write that the large repository lowered reuse at both distances and more at the deep
  module, and give the difference of differences with its interval.
- **Author:** Fixed: Section 4.6 now says size matters more when the helper is far, gives the A' effect at the sibling module and the difference between the 2 distances, -0.16 (-0.28 to -0.05), recomputed in `results/review-numbers.json`; C47 updated; the abstract says the large repository lowered reuse at both distances and most at the deep module.

### B5. The sensitivity statements and the account of CLI versions do not match the files
- Where: Section 4.3 ([C38]), Section 6 ("the results that change are named in sections 4.2 and
  4.3", "updated itself twice ... 2.1.353 to 2.1.355"), Section 3.7 ("2 further sections").
- Observed: on the sessions of CLI 2.1.354 alone the verdict of the opaque name changes from
  "refuted" to "not enough to say"; the paper names only the deep module as a result that
  changes. The study ran on 5 versions (P2 and stage A 2.1.353 and 2.1.354, P3 2.1.354, A'
  2.1.354 and 2.1.355, B 2.1.355, the set aside repeat 2.1.356, the repeat 2.1.357), and
  `CRITERIA.md` has 3 dated sections on version changes.
- Evidence: `results/a2/analysis-v354.json`, `contrasts.N1`: -0.0504 [-0.1087, 0.0072], verdict
  "not enough to say". `version` field of `out/*/runs.jsonl`.
- Why it matters: Section 6 tells the reader that every result that depends on the version is
  named, and one is not. For haiku and sonnet alone the A' interval of the name effect also
  reaches -0.13, so "no fall of 10 points" in A' rests on pooling with 2 models that sit at 1.0.
  The repeat (2 models, +0.03, -0.04 to +0.09) does exclude it.
- Action: name the N1 change in Section 4.3 and in C38; rest the "no fall of 10 points" claim on
  the repeat; give the version of every stage in one table and correct Sections 3.7 and 6.
- **Author:** Fixed: Section 4.3 and C38 name the N1 change on the single version sessions and the haiku and sonnet interval; the claim that the name does not lower reuse by 10 points now rests on the repeat (Section 5, C53). Section 3.3 has a table of dates and versions per stage (C55); Sections 3.7 and 6 corrected (4 updates, 3 sections).

### B6. No reproducibility record
- Where: `README.md`, "Reproducibility" ("To be filled in as runs happen"); the paper has no
  such section.
- Observed: the process asks for a results table with the exact command behind each number, the
  environment (language and library versions, model versions, dates), runs and seeds, compute
  time and hardware, licences, and what each interval shows. None of this is in `README.md`.
  `results/context-check.json` holds checks of 2026-12-19 only, and the check of the clean folder
  is recorded with `"clean": false` (it lists an instruction file at user level).
  `CRITERIA.md` promises the context check before each stage; stages A', B and the repeat ran on
  2026-12-22 and 2026-12-23.
- Evidence: `README.md` lines under "Reproducibility"; `results/context-check.json`; my rerun
  needed only `analyze.py --stage <s>` and `analyze_b.py`, so the commands exist and work.
- Why it matters: without the record the numbers are properties of a run, not of the models, by
  the rule of the process. The evidence that the context was clean exists (pilot P1, the
  `--setting-sources project` flag, and the constant size of the first request shown above) but
  the reader is not given it, and the one file that should show it says "not clean".
- Action: fill the README section (command per table, versions, dates per stage, seeds per stage,
  hardware and time, licences, meaning of the intervals); explain the `clean: false` entry and why
  the listed file does not reach the session; add a check per stage, or the first request size
  per stage as evidence that the context did not change.

- **Author:** Fixed: README "Reproducibility" filled in (where runs ran with versions and dates, summed time, the command behind each table, the seed and draws, the meaning of the intervals, licences); the `clean: false` entry is explained in README and Section 3.3; the first request size for each stage and model at each hint level is in `results/review-numbers.json` and C56 as evidence that the context did not change. A new context check per stage was not run afterwards: a check made now would not show the state of past runs, and the request sizes do.

## Major

### M1. Section 3.7 leaves out the largest changes made after data
- Where: Section 3.7 table; Sections 3.2 and 3.6; `CRITERIA.md`, section dated 2026-12-20.
- Observed: the table lists 11 changes. It does not list: the ceiling and floor rule; pilot P3
  and the whole of stage A' with its predicted signs; the replacement of the mixed model for H6
  by Cochran's Q and the new H6 verdict rule; the repeat redefined as a repeat of A'; the rerun
  of sessions refused by a limit (the original text makes them invalid). Sections 3.2 and 3.6
  present the ceiling rule, A' and Cochran's Q as the plan.
- Evidence: `CRITERIA.md` lines 336 to 388 against Section 3.7.
- Why it matters: the introduction promises that rules added after data are listed in Section
  3.7. Stage A' carries most of the abstract, and it was designed after about 1 130 stage A
  sessions had run.
- Action: add these rows. Say in Section 3.2 that A' was added after the first stage A data and
  before any A' data, and that its verdicts are confirmatory only in that sense.
- My reading of whether the late rules are fitted to the result: the ceiling rule moves H5 and
  H8 in stage A from "refuted" to "not testable" and creates no positive finding; the trace rule
  is confirmed by an independent match (above); the `harness_denied` rule changes no verdict
  (`sensitivity_harness_denied_kept`); the P3 rule was fixed before P3 ran. I found no rule that
  produces a headline result. The one handled differently from its precedents is in M4.
- **Author:** Fixed: Section 3.7 lists the ceiling and floor rule, P3 and A' with its predicted signs, Cochran's Q for H6 with its verdict rule, the repeat as a repeat of A', the rerun of limit refusals and the version rule; Section 3.2 says A' was written after about 1 130 stage A sessions and before any P3 or A' data, so its verdicts are confirmatory in that sense only.

### M2. In stage A' the properties of the helper are changed inside the map as well
- Where: Sections 4.3 and 5 ("Once the agent is pointed toward the helper, its properties matter
  a little. Without a docstring, or among decoys ..."), abstract, [C37][C38].
- Observed: the map of H2 is built from the rendered repository. With S1 the helper's entry
  loses its description line; with N1 the entry carries the opaque name; with Z1 the map lists
  the functions of about 300 files, including the stale decoy under the helper's own name. No
  decoy was called in A' (0 of 240), and 49 of 52 baseline sessions without reuse never opened
  the helper's file.
- Evidence: `src/render.py`, `public_functions` and the H2 branch; mean session cost at Z1 is
  0.42 USD against 0.05 to 0.06 in the other A' conditions (`secondary.*.cost_usd_mean`).
- Why it matters: for sessions that never open the file, the docstring in the file cannot act.
  The measured effects are effects of what the map says about the helper and of how long the map
  is. "Among decoys" names a cause that the data do not show.
- Action: describe the 3 effects as effects of the map entry and map length; drop "among decoys"
  or support it; list the bundle in Z1 (files, map length, 2 decoys) as not separable.
- **Author:** Fixed: Section 3.2 says a variation in A' also changes the helper's map entry; Sections 4.3 and 5 describe S1, N1 and Z1 as effects of the map entry and map length more than of the code, and say that the parts of Z1 cannot be separated; "among decoys" removed from the discussion.

### M3. "Not found" under the map is not a failure of search
- Where: Section 4.5, Section 5 paragraph 2, abstract ("the failure is in search, not in
  choice"), [C41].
- Observed: with the map, the helper's module, signature and first docstring line are in the
  context from the start. Haiku did not reuse in 49 of 60 baseline sessions with this
  information in context. The trace label says only that no tool output showed the helper.
- Evidence: `reuse.claude-haiku-5-5.base` 11 of 60; Section 4.5 last sentence states the caveat.
- Why it matters: for the map conditions the split "did not find" against "found and rewrote"
  is not measured; the agent may have ignored a line it was given. The abstract's sentence is
  true for the conditions without a hint only.
- Action: keep "search, not choice" for H0, and say that under the map the label cannot tell a
  missed line from a choice.
- **Author:** Fixed: Section 4.5 says that under the map the label cannot tell a missed line from a line read and set aside; the abstract keeps "search, not choice" for the condition without a hint only.

### M4. Runs and outcomes that the criteria promise to report are missing
- Where: Sections 4.2, 4.3, 4.7; `CRITERIA.md` ("Every run that was started is reported",
  "Secondary outcomes ... reported for every condition", H3b, H7).
- Observed and evidence:
  - stage A' had 5 invalid sessions (2 timeouts, 2 CLI errors, 1 refused write); Section 4.3
    gives no count;
  - 962 stage A sessions and 6 A' sessions were refused by a usage limit and run again; Section
    4.2 says "All 2 880 sessions ran";
  - H3b is not reported: in A' the removal of the docstring lowered reuse more than the opaque
    name, by 0.063 (0.021 to 0.106), the opposite of the expected order
    (`H3b_S1_minus_N1`);
  - correct share, own function share (74 of 547 sessions without reuse in A' wrote a separate
    function) and cost are in `analysis.json` and not in the paper;
  - a preliminary analysis of A' at about 1 060 sessions exists on the server
    (`results/a2/analysis-prelim.json`) and is not mentioned;
  - the first attempt of the repeat (178 sessions on 2.1.356) is set aside, while a version
    change inside stages A and A' was handled by continuing and a sensitivity analysis. The
    paper does not say whether those 178 sessions were evaluated before the decision.
- Why it matters: full reporting is a rule of the process, and the different handling of the 3
  version changes needs a reason that does not depend on the data.
- Action: add the counts and a table of secondary outcomes (appendix is enough); report H3b;
  state that the 178 sessions were not evaluated before the decision, or report their shares.
- **Author:** Fixed: invalid counts and limit reruns for A and A' are in Sections 4.2 and 4.3 (C61); H3b is reported in Section 4.3 (C59); a table of secondary outcomes per stage is Section 4.8 (C57, C58, C60, C62); the preliminary A' analysis is mentioned in Section 4.3; Sections 3.3 and 4.7 say the 178 set aside sessions were not evaluated before the decision. Disagree in part on the different handling: the owner decided case by case when the runner stopped, before evaluation each time; the paper states the decisions and does not claim a rule for them.

### M5. "No difference" between the sibling and the deep module is read at the floor
- Where: Section 4.2 ("there is no difference to speak of", 9 of 240 against 8 of 240), [C12].
- Observed: both shares are under 0.05, where the paper's own floor rule says a fall cannot
  show. Off the floor the deep module is lower: -0.05 in A', -0.11 in the repeat, -0.06 and -0.23
  in stage B.
- Evidence: `results/a/analysis.json` `reuse_pooled.D1`, `D2`; C38, C52, C47.
- Why it matters: the sentence reads as "distance beyond the file does not matter", which the
  later stages contradict. The dated section of `CRITERIA.md` asks for D1 against D2 with an
  interval, and none is given.
- Action: say that the comparison is not testable at this floor, and point to A' and the repeat.
- **Author:** Fixed: Section 4.2 says the 2 levels cannot be told apart at this floor and points to the later stages, where the deep module is lower.

### M6. Statements in the discussion that go past the data
- Where: Section 5.
- Observed:
  - "it means that measures of duplication in agent code, as in [S07][S08], mostly measure
    search" is a claim about other studies (several turns, real pull requests) drawn from
    one turn synthetic tasks;
  - "an agent that has read the helper calls it; the design does not test this step directly":
    marked as a reading, which is right, but the data give more: in stage B 801 of 812 sessions
    that read the helper's file before the first edit reused it, in the repeat 250 of 257. The
    data also show that reading is not needed: with the named rule 240 of 240 sessions reused
    and 68% read the file;
  - "every model calls it, whatever its name, docstring or the size of the repository": 4 of 719
    such sessions did not (N1 1, S1 2, Z1 1).
- Why it matters: guesses stated as facts, and one usable result left out.
- Action: mark the first as a hypothesis; add the conditional shares as an association, not a
  cause; write "in 99% or more of sessions".
- **Author:** Fixed: the duplication sentence is marked as a suspicion we did not test; the conditional shares (C58) are added as an association, with the H3 case that shows reading is not needed; "every model calls it" became "in 99% or more of sessions".

### M7. Limitations that are missing
- Where: Section 6.
- Observed: not named: all models are Claude models in one harness under one account (the
  process requires this sentence); the task always names the file to edit; spec tasks (B3); the
  repeat covers haiku and sonnet, 4 conditions, the same 20 families, 1 day later; pilots P2 and
  P3, which chose both baselines, used 5 of the 20 families and 2 models; pooled shares average
  2 models at 1.0 with 2 that respond (0.78 is the mean of 0.18, 0.95, 1.0, 1.0), so a pooled
  contrast depends on the model mix; intervals rest on 20 clusters; refused tool calls touched
  16% of valid stage A sessions and 27% of A' sessions (Section 6 says "some").
- Evidence: `results/*/sessions.csv`, column `denied`: 471 of 2 879 and 578 of 2 155.
- Why it matters: each of these bounds where the result can be used.
- Action: add them; for the refused calls give the counts and the split by kind.

- **Author:** Fixed: Section 6 now names one harness and one account with Claude models only, the task naming the file to edit, spec tasks, the scope of the repeat, the pilots on 5 families and 2 models, pooled shares over a model mix, 20 clusters, and the counts of sessions with a refused call (C60); the split by kind from this review was added and later removed (B7, round 2).

## Minor

### m1. Holm p of 0.001 is the floor of the Monte Carlo test
- Where: Sections 4.2 and 4.4, C09, C14, C35, C40.
- Observed: with 10 000 draws the smallest p is 1/10 001, so Holm gives 0.001 (0.0009 in A').
  The exact sign flip p for D_near is 1.9e-6 (Holm 2e-5).
- Action: write "at most 0.001", or use the exact test (20 families allow full enumeration).
- **Author:** Fixed: "Holm p at most 0.001" in Sections 4.2 and 4.4. The exact test is not used, so that the analysis stays as fixed.

### m2. Model difference in stage A is diluted by 10 conditions at the ceiling
- Where: Section 4.4, C14.
- Observed: "no difference of 10 points or more" is true for shares over all 12 conditions. At
  D1 fable is 11.7 points above haiku (7 of 60 against 0 of 60).
- Action: say that the verdict is about the pooled share.
- **Author:** Fixed: Section 4.4 says the verdict is about the pooled share and is diluted by 10 conditions at the ceiling.

### m3. Small mismatches of numbers and dates
- "0.22 above the map" for all 3: the search line is +0.21 (0.2143).
- `CRITERIA.md` says 1 386 A' sessions ran on 2.1.354; `runs.jsonl` has 1 390. The single
  version analysis uses 1 260 (whole blocks only); say so.
- The section of `CRITERIA.md` headed 2026-12-20 is in a commit dated 2026-12-19 18:22 +0300.
- `results/p2-summary.json` still shows 4 "read_rewrote" under the trace rule that was later
  replaced.
- Numbers without a tag: 173 sessions and the versions in Section 3.7, the versions in Section 6.
- C50 points to `out/`, which is not in git; `results/*/sessions.csv` is enough.
- **Author:** Fixed: "0.21 to 0.22" in Section 4.3 and C36; the 1 386 against 1 390 and the heading date are corrected in a new dated errata section of `CRITERIA.md` (the 1 260 sessions of the single version analysis are named there); versions and the 173 sessions now carry C55; C50 points to `results/`. `results/p2-summary.json` is left as written at P2 time; the paper uses the rescored P2 (C07).

### m4. Wording of a null from a small source
- Where: Section 2, [C21][S05].
- Observed: "did not raise reuse" for 0.72 against 0.65 on 30 tasks, sign test p 0.625.
- Action: "gave no evidence of a rise (30 tasks)".
- **Author:** Fixed: Section 2 and C21 now say "gave no evidence of a rise (30 tasks)".

### m5. Abstract
- Observed: no interval is given; the repeat is not said to cover 2 models; A' is not said to be
  added after the first data.
- Action: one clause each.
- **Author:** Fixed: the abstract gives the intervals of the 2 main contrasts, says the repeat covers 4 conditions and 2 models, and that A' was added after the first data of stage A.

### m6. `README.md` method section is out of date
- Observed: it still says "Draft", lists 3 hint levels, "2 or 3 similar decoys", "around 20
  families".
- Action: bring it in line with the paper.
- **Author:** Fixed: README method brought in line with the paper.


## Novelty

The paper makes no claim of being first. Section 2 and README "Prior work" agree, and the list
"What we do not claim as new" is honest. Nothing to correct.

## Blockers

- B1. Section 4.5 and C13: 4% is the share among all D1 and D2 sessions, among sessions without
  reuse it is 0.6%; C14 has 719 blocks.
- B2. The H1 line is misquoted and contains a request to call existing functions; the effect is
  credited to search alone.
- B3. Abstract and discussion omit that the headline holds for tasks that state the full rule;
  P3 shows 30 of 30 reuse without a hint for conv tasks.
- B4. "Size matters only when the helper is far" contradicts C37 and rests on a wide interval.
- B5. The N1 verdict changes on single version data and is not named; the account of CLI
  versions in Sections 3.7 and 6 is out of date.
- B6. README "Reproducibility" is empty; the context check is recorded as not clean and only for
  2026-12-19.

## Round 2

Checked on 2026-12-23, closure only: the author's answers above, the changed `paper/paper.md`,
`CLAIMS.md` (C13, C14, C21, C36, C38, C47, C50, new C55 to C62), `README.md`, the errata section
of `CRITERIA.md`, `src/review_numbers.py` and `results/review-numbers.json`.

Recomputed:

- `src/review_numbers.py` was rerun on the server; the output is byte for byte the committed
  `results/review-numbers.json`.
- Independent code over `out/<stage>/eval.jsonl` and `runs.jsonl` gave the same numbers for C55
  (versions, dates, 2 707 and 173, 1 390 and 770), C57 (467 of 469, 539 of 547, 496 of 496, 166
  of 166), C58 (2 336 of 2 341, 1 046 of 1 059, 801 of 812, 250 of 257; 240 of 240 and 68% for
  the named rule), C59 (0.063, 0.021 to 0.106), C60 (471, 578, 456, 165), C61 (962 and 9 records;
  invalid 1, 5, 4, 2) and C62 (54, 74, 57, 18; cost 0.42 USD at Z1).
- C13 (3 of 463, 19 of 480, 16 of 19), C14 (719 blocks) and C47 (-0.16, -0.28 to -0.05) match my
  round 1 numbers. C56 matches the ranges in `first_request_tokens`; the largest map request is
  61 939 tokens against 9 000 to 9 600 for the small repository.
- Abstract: 96 points (93 to 99), 21 points (17 to 26), 30 of 30, 78% and 18% all match.
  Section 5: 97% to 99.8% matches (250 of 257 is 97.3%, 2 336 of 2 341 is 99.8%).
- README: summed session time per stage matches `secs` in `runs.jsonl` (0.29, 0.37, 10.17,
  23.82, 5.59, 2.03 hours); the flags in the command table exist in the scripts.
- The set-aside attempt has 178 lines in its `runs.jsonl` and no evaluation file on the laptop
  or on the server, which agrees with "set aside before any of it was evaluated".

### Blockers of round 1

- **B1: closed.** Section 4.5, Section 5, C13 and C14 carry the corrected numbers, with a script
  behind them.
- **B2: closed.** Section 3.2 quotes the exact H1 and H3 texts; the abstract and Section 5 name
  both parts of H1, and Section 5 says a line asking only for a search was not tested. A
  leftover label is in m7 below.
- **B3: closed.** The abstract, Section 5 and Section 6 state the condition "the task text
  states the whole rule", give the correct share of own code (C57) and the P3 conv result as
  pilot data.
- **B4: closed.** Section 4.6 says "more when the helper is far", gives the A' effect at the
  sibling module and the difference of differences with its interval.
- **B5: closed.** Section 4.3 and C38 name the change of the name verdict; the claim rests on the
  repeat; Section 3.3 has the table of versions; Sections 3.7 and 6 are corrected.
- **B6: closed.** README has the environment, runs, commands, seeds, interval meaning and
  licences; the `clean: false` entry is explained; the first request sizes per stage, model and
  hint level stand in for a check per stage. I accept the author's reason for not running a new
  context check now.

### Major remarks of round 1

- **M1: closed.** Section 3.7 lists the 6 missing changes; Section 3.2 says when A' was written.
- **M2: closed.** Sections 3.2, 4.3 and 5 and the abstract describe the A' variations as changes
  of the map entry and map length, and say the parts of Z1 cannot be separated.
- **M3: closed.** Section 4.5 says what the label cannot tell under the map; the abstract keeps
  "search, not choice" for the condition without a hint.
- **M4: closed.** Invalid counts, limit reruns, H3b, the table of secondary outcomes, the
  preliminary analysis and the status of the 178 sessions are in the paper. On the different
  handling of the 3 version changes I accept the answer: the paper states each decision, makes
  no claim of a rule, and says the decision on the repeat came before evaluation.
- **M5: closed.** Section 4.2 says the 2 levels cannot be told apart at the floor.
- **M6: closed.** The duplication sentence is a stated suspicion; the conditional shares are
  given as an association; "99% or more".
- **M7: closed.** All listed limits are in Section 6.

Minor remarks m1 to m6: closed, with `results/p2-summary.json` left as it was and the reason
given.

### New remarks

### B7. The split of refused calls in Section 6 has no row and no script
- Where: Section 6, last paragraph ("14 of 1 055 were reads or searches"), next to [C60].
- Observed: C60 covers the counts of sessions with a refused call. The split by kind is taken
  "by the count in the review". That count came from a throwaway script of mine with a crude
  pattern match on the command text; it is not in `src/`, and `review_numbers.py` does not
  compute it.
- Evidence: `CLAIMS.md` C60; `src/review_numbers.py` (no classification of refused calls).
- Why it matters: a number in the paper without a registry row and without a command that
  produces it. A review may point at a number, but it is not evidence for one.
- Action: add the classification to `review_numbers.py` with its rule written out, register
  the result, and cite that; or drop the split and keep only C60.
- **Author:** Fixed: the split by kind is removed from Section 6; only C60 (counts of sessions with a refused call) stays.

### m7. H1 is still called "the search line" in places
- Where: abstract, last sentence; Section 4.7 ("the search line raised it by 0.44", "with the
  search line 96% read its file").
- Observed: elsewhere the paper says "the line H1" and names both of its parts.
- Action: use one name.
- **Author:** Fixed: "the line H1" in the abstract and Section 4.7.

### m8. Cost range in Section 4.8 and C62
- Where: Section 4.8, C62 ("0.05 to 0.06 USD on average in A'").
- Observed: the condition means are 0.045 (H3) and 0.047 (H0) up to 0.060; the range came from
  my round 1 text, which rounded.
- Evidence: `results/a2/analysis.json`, `secondary.*.cost_usd_mean`.
- Action: write 0.045 to 0.06.
- **Author:** Fixed: 0.045 to 0.06 USD in Section 4.8 and C62.

### m9. lme4 version in README
- Where: `README.md`, "Where things run" ("lme4 2.0.64").
- Observed: `results/a/h6.json` and `results/b/glm.json` record `lme4_version` 2.0.6.
- Action: correct the version.
- **Author:** Fixed: lme4 2.0.6 in README.

### m10. One sentence in Section 5 is wider than its data
- Where: Section 5, paragraph 1 ("the agents do look when the task cannot be solved without the
  project").
- Observed: it rests on 30 pilot sessions of 2 models on 5 families without a hint, and on the
  conv variation of A', which had the map.
- Action: tie it to those sessions ("in these sessions the agents did look").
- **Author:** Fixed: Section 5 now says "in these sessions, where the task could not be solved without the project, the agents did look".

### m11. Registry details
- C14 still says "Holm p 0.001"; the paper says "at most 0.001".
- C57 lists Sections 3.1 and 5 as its place; it is also used in the abstract, Section 4.8 and
  Section 6.
- **Author:** Fixed: C14 says "at most 0.001"; C57 lists the abstract, 3.1, 4.8, 5 and 6.

### Open blockers after round 2

- B7. The split of refused calls by kind in Section 6 needs a script and a registry row, or
  should be removed.

B1 to B6 and M1 to M7 are closed.
