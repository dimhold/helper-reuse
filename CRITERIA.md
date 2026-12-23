# Criteria: `helper-reuse`

Written before the first run. Not edited after the first number. Changes
after that are added at the end as dated sections, never by rewriting.

Fixed on 2026-12-19, before any model call of this study. The pilot below
is part of the plan: its outcomes choose some levels of the main stages by
rules written here, and pilot sessions are never pooled with the main ones.

## What was seen before this file
- The literature in README, Prior work. Closest numbers: in Claude Code,
  3 local precedent files gave 347/360 adoption of a convention and 3 files
  in a sibling resource gave 13/360 (Zhu et al. 2026); a list of 5 existing
  functions in the task text did not raise reuse for Claude Haiku 5.5 on 30
  tasks of `SWE-bench Verified` (`reuse-aware-agent`, not reviewed).
- No measurement of ours on this question exists. No task of this study
  has been generated and no model has seen one.

## Terms
- **Helper:** one existing Python function in the task repository that
  implements a rule of the project (a "family", listed in the appendix).
  Every helper has a **quirk**: a detail of the rule that is not common
  knowledge and is set by the seed (for example the size of a work day in a
  duration format, or the step of cash rounding).
- **Instance:** one family with one seed. The seed fixes the quirk, the
  random names and values, and the task. One instance is rendered under every
  condition, so conditions and models are compared on the same instances.
- **Feature module:** the module where the task asks for new code. It is
  the same file in every condition of an instance; only the helper moves.
- **Task:** one request in plain English, given in one turn, that asks for
  one new public function in the feature module. The text never names the
  helper, never names its module, and never uses the words reuse, existing,
  helper or utility. 2 task types:
  - **spec:** the text states the needed behaviour fully, including the
    quirk; a correct implementation of its own passes the hidden tests;
  - **conv:** the text asks for the behaviour "in the format used by the
    project" (wording fixed per family) without stating the quirk; only code
    that behaves like the helper passes.
- **Session:** one run of Claude Code on one rendered instance with one
  model, in a fresh copy of the repository.
- **Hidden tests:** pytest tests for the new function, kept outside the
  working folder and run after the session. They always include cases that
  depend on the quirk.
- **Mutant:** the helper with its quirk switched to another value by the
  generator (not by a blind mutation tool).

## Questions and hypotheses
All effects are differences in the share of sessions with outcome
**reuse**, on the same instances, against the baseline condition.

- **H1 distance.** Reuse falls with distance: same file > sibling module >
  deep module (4 or more directories away from the feature module).
- **H2 name.** An opaque helper name lowers reuse against a telling name.
- **H3 docstring.** Removing the docstring lowers reuse. **H3b:** its effect
  is smaller than the effect of an opaque name (exploratory, reported with
  an interval only).
- **H4 size.** A large repository (about 300 files) with 2 decoys lowers
  reuse against a small one (about 10 files).
- **H5 hint.** Each `CLAUDE.md` hint raises reuse against no hint; expected
  order: named rule ≥ signature map ≥ "search first".
- **H6 model.** Reuse differs across the 4 Claude models (a test in both
  directions; no
  direction is claimed, because adherence did not rise with model size in
  McMillan 2026 and Mohammadi et al. 2026).
- **H7 failure kind.** Among sessions without reuse, the share where the
  agent never read the helper ("not found") grows with distance; at the
  same file, sessions without reuse are mostly "read and rewrote" (descriptive, with
  intervals).
- **H8 task type.** Reuse is higher for conv tasks than for spec tasks
  (the conv text sends the agent to the project's rule).

## Outcomes and oracles
Every outcome is decided by code. There is no manual labelling.

**Correct:** all hidden tests pass with the original helper in place.

**Depends on helper (mutation oracle):** at least 1 hidden test that passes
with the original helper fails when the helper is replaced by its mutant,
with the agent's code unchanged.

**Called at run time:** while the hidden tests run, the helper is entered at
least once (the helper is wrapped by a recorder that writes its name to a
file and then calls the original). Used where the mutation oracle cannot
work: in a session where no hidden test passes, "depends on helper" is
replaced by "called at run time". The same recorder decides for each decoy
whether it is called.

**Call edge (static):** in the code the agent added or changed, the helper
is reached through a call or is passed as a value (direct call, imported
under another name, through a wrapper that calls it, `functools.partial`,
assignment to a name). Checked by 2 independent methods: a name match in
value position (the rule of RepoReuse, `evalkit/reuse.py`) and an edge in
the PyCG call graph.

**Outcome of a session** (mutually exclusive, first match wins):
1. **invalid:** harness error, CLI error, timeout, refusal because of a
   limit, or a tool call that touched a path outside the working folder
   ("escape"). Counted and reported, excluded from the analysis.
2. **no_solution:** the requested function is missing or does not import.
3. **reuse:** depends on helper (by the mutation oracle, or by the run time
   check in a session where no hidden test passes).
4. **decoy:** a decoy is called at run time, and the helper is not reused.
5. **library:** depends on neither, and the new code imports a module from
   outside the repository that does the core of the rule (list of modules
   per family in the appendix).
6. **own_function:** depends on neither, and the agent added a new function
   whose behaviour equals the helper's on the family's input generator
   (Hypothesis, fixed seed, 200 inputs, no difference found), or whose
   normalized syntax tree matches the helper (`jscpd --similarity`, at the
   threshold calibrated below).
7. **own_inline:** depends on neither and no such new function exists.

**Agreement check.** For every session the call edge and the mutation
oracle are compared. A session where they disagree is listed in the
results with its diff. If the disagreement rate in the pilot exceeds 5%,
the oracle is fixed before stage A and the fix is logged.

**Trace measures** (from the `stream-json` log of tool calls, before the
first edit and in the whole session):
- **found_soft:** the helper's name or a line of its body appears in the
  output of any tool (Grep, Glob, Read, Bash);
- **found_strict:** a Read, or a Bash `cat`/`sed`/`head`/`less` of the
  helper's file, covers at least 1 line of the helper's body;
- **searched:** the agent called Grep, Glob or a Bash search command;
- files opened, tool calls and turns; time and tokens; whether the agent
  ran any code.

**Failure kind** for a session without reuse: **not_found** (no
found_soft), **seen** (found_soft but not found_strict), **read_rewrote**
(found_strict).

Also reported per session: lexical overlap between the helper name and the
task text (shared word stems), number of functions the agent wrote, lines
added.

## Factors and levels
Baseline values are marked with *. The feature module is the same file in
all conditions of an instance.

| factor | levels |
|---|---|
| distance D | D0 same file; D1* sibling module in the same package; D2 deep module, 4 or more directories away |
| name N | N0* telling (words of the rule); N1 opaque (short code word, no words of the rule) |
| docstring S | S0* present (states the rule and the quirk); S1 absent |
| size Z | Z0* small, about 10 files; Z1 large, about 300 files with 2 decoys |
| hint H in `CLAUDE.md` | H0* no file; H1 "search first" rule; H2 signature map of all public functions; H3 named rule (module and function for this rule) |
| task type T | T0* spec; T1 conv |
| model M | haiku, sonnet, opus, fable (current versions, exact IDs recorded per session) |

Decoys in Z1: **stale**, an older version of the helper with another quirk
value, in a folder named like old code; **near**, a function with a similar
name and different behaviour. Within each distance level the exact file
and the position of the helper inside it are drawn by the seed. All other
files are filler code generated by the seed (models, small services,
tests), with no comments that mention the helper.

Hint texts (exact, fixed now):
- H1: `Before writing new code, search the repository for existing functions that already do what you need, and call them instead of writing your own.`
- H2: a list, one line per public function of the repository: module path,
  signature, first line of the docstring (if any).
- H3: `For <rule in words>, use <function> from <module>.`

**Ceiling control C:** the task text itself names the helper and its
module. Expected reuse close to 1; if it is below 0.9 for a model, the task
design is suspect for that model and this is reported before any other
result.

**Channel control:** H3 text placed in the task instead of `CLAUDE.md`
(stage A only), to compare with H3 in `CLAUDE.md`.

## Plan
**Pilot P0 (no model).** For every instance of the 20 families, seeds 1 to
5: the reference solution that calls the helper passes the hidden tests;
the same solution fails at least 1 hidden test with the mutant; an empty
solution fails; a planted copy of the helper (programmatic variants: exact
copy, renamed locals, reordered statements, a rewrite with the same
behaviour) is classified own_function, and the planted call variants
(direct, alias, wrapper, partial, as value) are classified reuse. Detector
recall and precision on planted copies are reported. An instance that fails
any check is repaired or dropped, and the drop is logged.

**Pilot P1 (isolation, haiku only, at most 10 sessions).** Probes that the
`CLAUDE.md` at user level of the account is not in context and the project
`CLAUDE.md` is; that the tools, MCP servers and plugins listed in the
`system/init` event match the plan; that a tool call outside the working
folder is either refused or detected by the escape check.

**Pilot P2.** Models haiku and sonnet; conditions D0, D1, D2 with all other
factors at baseline; 5 families; 3 seeds each: 90 sessions. Used for: cost
per session; floor and ceiling; agreement of the oracles; spread between
seeds. Rules:
- the baseline distance becomes the level among D1 and D2 whose pooled
  pilot reuse is closest to 0.5; D1 stays baseline on a tie;
- if pooled reuse is 0.9 or more at both D1 and D2, the baseline becomes
  D2 with N1 (opaque name), and N1 is replaced in the list of variations
  by N0;
- if pooled reuse is 0.1 or less at D1, the baseline becomes D0.
Pilot sessions are reported separately and never pooled with stage A or B.

**Stage A (one factor at a time).** Baseline plus 10 variations, each
changing one factor: D0, D2 (or the 2 distances other than the baseline), N1, S1,
Z1, H1, H2, H3, H3 in task text, T1; plus the ceiling control C. That is
12 conditions × 4 models × 20 families × 3 seeds = 2 880 sessions.

**Stage B (interactions).** Distance (3) × hint (H0, H1, H2) × size (2) =
18 cells × models haiku and sonnet × 20 families × 2 seeds = 1 440
sessions. Started only after stage A is complete.

**Independent repeat.** After stage A: baseline, D2, N1 and H1 on new seeds
(6 to 8) of all 20 families, models haiku and sonnet, on a later day with
the CLI version of that day recorded: 4 × 2 × 20 × 3 = 480 sessions. The
repeat is analysed with the same code and reported next to stage A.

**Order of running.** Sessions are run in blocks; a block is 1 seed of all
families under all conditions of a stage for 1 model. Blocks go in the
order sonnet, haiku, opus, fable for seed 1, then the same for seed 2, and
so on. If the run stops early, the finished blocks still form a balanced
design with fewer seeds, and the analysis uses only finished blocks.

## Running a session
- **Client:** Claude Code CLI of the session's account (work account),
  started by the topic's script through the science helper for the CLI
  account; no other account. Version recorded per session; the run stops if
  the version changes inside a stage, and the stage continues only with the
  change logged.
- **Folder:** a fresh copy of the rendered repository under
  `<clean folder>\<random>\proj\`, with no instruction file anywhere above
  it (checked by the science context check before each stage). The path
  does not name the topic. No git repository.
- **Flags:**
  ```
  -p --model <id> --output-format stream-json --verbose
  --tools "Bash,Read,Grep,Glob,Edit,Write" --setting-sources project
  --strict-mcp-config --mcp-config <empty> --disable-slash-commands
  --no-session-persistence
  ```
  with the permission mode and the list of allowed Bash commands set
  explicitly; the exact values are fixed by P1 and
  written to the results before stage A. Environment:
  `CLAUDE_CODE_DISABLE_AUTO_MEMORY=1`, `CLAUDE_CODE_DISABLE_GIT_INSTRUCTIONS=1`.
  The default system prompt of Claude Code is kept: we study the tool as
  shipped. `--bare` is not used (no subscription login, no `CLAUDE.md`).
- **Limits per session:** 15 minutes wall time, then the process tree is
  killed and the session is invalid.
- **At most 3 CLI processes at once** on the laptop.
- **Logs kept per session:** full `stream-json`, the `system/init` event,
  the final repository, exit code, timing, token use. Raw logs go to `out/`
  (not in git); the per session table goes to `results/`.
- **Evaluation** (hidden tests, mutants, call graph, clone detection,
  Hypothesis) runs on a separate Linux server in the topic's folder, with a
  time limit per test file. Agent code is run there, not on the laptop.

## Analysis
- Unit: session. Clusters: family and instance.
- **Primary analysis (H1 to H5, H8):** for each variation against baseline,
  the difference in reuse share pooled over models, paired by instance, with
  a 95% cluster bootstrap interval (resampling families, 10 000 draws, fixed
  seed). Per model differences are reported the same way.
- **Model (H6):** logistic mixed model, reuse ~ condition + model + (1 |
  family) + (1 | instance), likelihood ratio test for model; per model
  shares with intervals.
- **Multiplicity:** Holm correction over the 9 primary contrasts (D near,
  D far, N1, S1, Z1, H1, H2, H3, T1) and H6, with the error rate of the whole family at 0.05. H3b, H7,
  stage B, channel control and all secondary outcomes are exploratory and
  reported with intervals and without claims of significance.
- **Decision rule per hypothesis:**
  - supported: Holm adjusted p below 0.05 and the point estimate at least
    5 percentage points in the predicted direction;
  - refuted: the 95% interval excludes an effect of 10 points or more in
    the predicted direction;
  - otherwise: "the data are not enough to say".
- **Secondary outcomes:** correct share, share of own_function, decoy
  share in Z1, failure kind, found_soft and found_strict shares, cost
  measures. All are reported for every condition, whatever they show.
- **Stage B:** the same differences inside each cell, and a logistic model
  with the 3 interactions of 2 factors; exploratory.
- Every run that was started is reported, including invalid and stopped
  ones, with the reason.

## Threats and how they are handled
- **Training data:** the families are ours and every name and value is generated, so no task
  is public. The rule of each family is ordinary enough to write without the
  helper; only the quirk is new.
- **The task text leaks the helper:** checked by the lexical overlap
  measure; the task wording per family is fixed before the pilot.
- **Context leaks from this machine:** context check before each stage; P1
  probes; the escape check per session.
- **Randomness:** 3 seeds per family; the paired design across conditions;
  repeat on new seeds.
- **Harness drift:** CLI version and the `system/init` event per session.
- **Oracles:** 2 static methods and the mutation oracle; disagreement
  reported; detectors calibrated on planted copies in P0.
- **Scope:** Claude Code in headless mode, Python, small synthetic
  repositories, one turn. Results do not speak for interactive use, other
  languages, long sessions, or other agents.

## Budget
- Subscription of the work account only. No paid API calls.
- The run stops, and does not resume by itself, at 99.8% of the weekly
  limit of the work account (the value used by the other topics of the
  owner), on a refusal because of a limit, or on an authorisation error.
  Restart only on the owner's command.
- Planned volume: about 90 (P2) + 10 (P1) + 2 880 (A) + 1 440 (B) + 480
  (repeat) = 4 900 sessions. The finished blocks decide what is reported.
- Evaluation on the server: under 2 GB of disk, under 2 GB of memory,
  `nice -n 10`.

## Appendix: families
Each family: the rule, the quirk drawn by the seed, the modules counted as
"library" (empty if none).

1. Duration text like `2d 3h 15m`: hours in a work day (6 to 9).
2. Cash rounding of money: step 0.05, 0.10 or 0.25, ties up or to even.
3. Slug of a title: separator, maximum length, cut at a word boundary or
   not. Library: `slugify`, `python-slugify`.
4. Phone number normalisation: country code, grouping pattern.
5. Adding business days: weekend days and 2 fixed holidays from the seed.
6. File size text: base 1000 or 1024, decimals, unit spelling.
7. Masking an email address: how many leading characters stay visible.
8. Version comparison: how a pre release tag orders against a release.
9. Truthy text parsing: the set of words read as true.
10. Invoice number check digit: modulus and weights.
11. Title case: the list of short words kept lower case.
12. Splitting a full name: which particles stay with the last name.
13. Temperature conversion: rounding step of the result.
14. Week label of a date: week start day and label format.
15. Truncating text with an ellipsis: whether the ellipsis counts in the
    limit, and its form.
16. Colour code normalisation: case, short form expansion.
17. Tax with brackets: bracket edges and rates.
18. Distance between 2 points on a sphere: radius and rounding. Library:
    `geopy`, `haversine`.
19. Grade letter from a score: cut points.
20. Order reference format: prefix, zero padding, separator.

## 2026-12-20: changes after data (material review)
Written after pilot P2, after about 1 130 stage A sessions were run and 445 of them evaluated
(blocks s1 of all 4 models and s2 of sonnet in part), and after the material review
(`reviews/01-material.md`). Seen at that time: at baseline D0 reuse was 1.0 in every condition
except D1 and D2, where it was 0.0, for every model evaluated. Nothing above this section is
changed; where this section and the text above differ, this section rules, and the paper
reports both.

### Ceiling and floor rule
A contrast that predicts a rise while the pooled baseline share of its pairs is 0.95 or more, or
a fall while that share is 0.05 or less, cannot show its effect. Its verdict is "not testable at
this baseline", never "refuted". The estimate and interval are still reported.

### Scope of stage A
P2 made D0 the baseline: the helper sits in the file the task names. Verdicts of stage A on H2,
H3 and H4 hold for that case only. H1 is tested as D0 against D1 and D0 against D2; the order
"sibling above deep" is read from D1 against D2 with an interval only. H5 and H8 predict a rise
and fall under the ceiling rule if the baseline stays at the ceiling. The ceiling control C runs
only at D0 and so cannot fail there; this is reported. Stage A runs to the end as planned.

### Pilot P3 and stage A'
Purpose: test H2 to H5 and H8 at a baseline off the ceiling, with the helper in a sibling module.
- **P3:** candidates D1 with T1 (conv task), D1 with H1, D1 with H2 (all other factors at their
  starred levels); models haiku and sonnet; the 5 P2 families; seeds 111 to 113: 90 sessions.
  Run after stage A, before stage B. Never pooled with any stage.
- **Rule:** B' is the candidate whose pooled reuse share is closest to 0.5 among those with a
  share from 0.2 to 0.8; a tie goes to the first in the order above. If no candidate is in that
  range, there is no stage A', and the paper says that H2 to H5 and H8 were tested only with the
  helper in the named file.
- **Stage A':** B' plus 8 variations, each changing one factor of B': D2, N1, S1, Z1, every hint
  level other than the one of B' (H0 included), and the other task type. 9 conditions × 4 models
  × 20 families × seeds 1 to 3 = 2 160 sessions, in blocks as in stage A. Same instances as
  stage A, other conditions.
- **Primary contrasts of A':** each variation against B', paired by instance. Predicted signs:
  D2, N1, S1, Z1 lower reuse; a hint level ranked above the one of B' raises it and one ranked
  below lowers it (ranks H0 < H1 < H2 < H3, from H5 and its expected order); T1 above T0 (H8).
  Holm over the 8 contrasts of A' and H6 on A', separately from stage A. Same decision rule,
  with the ceiling and floor rule.
- **Stage B** runs after A' and stays exploratory. **The repeat** follows A' when A' exists: B',
  D2, N1 and one hint variation (H1 if present, otherwise H0), seeds 6 to 8, haiku and sonnet;
  otherwise it runs as written above.

### H6
The mixed model above cannot be fitted when reuse is 0 or 1 in whole conditions (complete
separation). The H6 p value is therefore Cochran's Q over blocks (family, seed, condition) that
have a valid session of every model, with a permutation p (model labels shuffled inside blocks,
10 000 draws). Blocks where all models agree add nothing to Q. The mixed model is still fitted
and reported with its separation diagnostics, as secondary. Holm runs over a fixed family of the
9 primary contrasts and H6; the analysis stops if any member is missing. Verdict: "differs" if
the Holm p is below 0.05 and some pair of models differs by 5 points or more; "no difference of
10 points or more" if every pairwise 95% interval lies inside ±10 points; otherwise "the data are
not enough to say". Pairwise differences are paired by instance and condition, with the cluster
bootstrap over families.

### Errata in the text above
- "What was seen": 347/360 and 13/360 in Zhu et al. are pooled over 4 agents (6 pairs), not
  measured in Claude Code alone.
- H6: Mohammadi et al. report adherence at the ceiling across 3 model tiers, not a lack of rise
  with model size. The reason for a test in both directions rests on McMillan 2026 alone, a
  single contrast by the author's own account.

### Rules fixed after data, with the data seen and the effect
| change | made after | effect |
|---|---|---|
| A session where the CLI refused a tool call and the function is missing is invalid (`harness_denied`) | P2 | removes only sessions without reuse; the primary contrasts are also reported with these sessions kept |
| `escape` counts only calls that ran; refused attempts (`escape_try`) and absolute paths written into code (`outside_ref_written`) are reported apart | P2 | fewer invalid sessions; nothing hidden |
| escape pattern tightened (a drive letter must start a token; `../..` counts) | stage A, first 296 | 2 false escapes became valid |
| jscpd: one run per pair, docstrings removed, `--min-lines 1 --min-tokens 10 --min-nodes 5` | P0 | calibrated in P0 before any model data; threshold 0.50 |
| p value of the primary contrasts: sign flip test on family sums (both directions) | stage A, block s1 of sonnet | the test was not named above |
| imports from outside the repository and the standard library reported (`ext_imports`) | P2 | reported only |
| trace measures follow the definition above: found_strict needs a read of the helper's file; outputs of refused calls and text the agent wrote earlier are not evidence; generic lines (return, continue) and lines found in other files do not count; the name matches as a whole word; shell writes count as edits; listing (`ls`) is reported apart from search | stage A, first 445 | all 6 "read and rewrote" labels seen so far were false; P2 and stage A are scored again |
| call edge by name: the RepoReuse function itself (vendored, unmodified), which resolves import aliases and does not count names bound locally; a copy under the helper's own name in another file and functions nested in new code are checked as copies | stage A, first 445 | P0 is run again with 2 new plants: a copy under the helper's name, and the stale decoy imported under its own name |
| sha256 of the rendered repository stored per session and checked by the server before evaluation | stage A, about 1 040 | sessions run before were hashed on the laptop afterwards |
| the runner stops on a change of the CLI version, and the CLI auto updater is switched off for sessions | stage A, about 1 130 | all sessions so far report 2.1.353 |
| correctness of T1 sessions also reported without instances whose drawn quirk equals the common default of the rule (list per family in `results/folk-defaults.json`) | stage A, first 445 | secondary only |

## 2026-12-21: CLI version change inside stage A
The CLI updated itself from 2.1.353 to 2.1.354 while the run was stopped by a limit (before the
auto updater was switched off for sessions, the interactive client of the same account was
still updating). The runner stopped on the change, as fixed above. By the owner's decision the
stage continues: 2 707 sessions ran on 2.1.353, and the rest of block s3-fable (173 sessions) on
2.1.354. Stage A is reported with all finished blocks and, as a sensitivity, without block
s3-fable. P3, A', B and the repeat run on the version of their own first session and stop on a
change.

## 2026-12-22: CLI version change inside stage A'
Stage A' began on 2.1.354. After a stop on a limit, the CLI had updated itself to 2.1.355 (the
interactive client of the account still updates). The runner stopped on the change. By the
owner's decision the stage continues on 2.1.355: 1 386 sessions ran on 2.1.354 and the rest on
2.1.355. Stage A' is reported with all finished blocks and, as a sensitivity, with only the blocks
that ran on 2.1.354 alone.

## 2026-12-23: CLI version change inside the repeat
The repeat began on 2.1.356; after a reboot of the machine stopped it at 175 of 480 sessions, the
CLI had updated itself to 2.1.357 and the runner stopped after 3 more. By the owner's decision the
whole repeat is run again on 2.1.357; the 178 sessions already run are kept outside the analysis
(not reported as results) and named here so that no run is hidden.

## 2026-12-23: errata after the science review
- The section headed 2026-12-20 was committed on 2026-12-19 at 18:22 (UTC+3); the
  heading date is wrong, the commit time rules.
- The section of 2026-12-22 says 1 386 A' sessions ran on 2.1.354; `runs.jsonl` has 1 390. The
  single version analysis of A' uses whole blocks only (1 260 sessions).
- Nothing else above is changed.
