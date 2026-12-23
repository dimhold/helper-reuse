---
slug: helper-reuse
question: When a repository already has a suitable function, what decides whether Claude Code calls it or writes a copy (distance to it, name clarity, docstring, repository size, a hint in CLAUDE.md, model), and is the failure "did not find it" or "found it and rewrote it"?
size: large
depth: fundamental
status: closed
lang: en
access: public
public_repo: https://github.com/dimhold/helper-reuse
doi: https://doi.org/10.5281/zenodo.25581531
started: 2026-12-19
closed: 2026-12-23
published: 2026-12-23
---

# Does a coding agent call the helper that is already there?

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25581531.svg)](https://doi.org/10.5281/zenodo.25581531)

## Answer

Claude Code calls an existing helper when the task points at its file, and almost never when
the helper sits one module away and nothing points to it. The sessions that missed it had not
found it. 1 line in `CLAUDE.md` asking the agent to search for existing functions and call them
brought reuse to about 100% for all 4 models.

- Helper in the file the task names: every model called it in every valid baseline session. One
  module away with no hint, reuse fell by 96 points (95% interval 93 to 99) [C09].
- None of the 463 stage A sessions without reuse at the sibling or the deep module had the helper
  in a tool output; only 3 of them searched before the first edit [C13].
- With the helper in a sibling module, a signature map in `CLAUDE.md` gave 78% (haiku 18%,
  sonnet 95%, opus and fable 100%); the line asking to search and call gave about 100%, 21 points
  (17 to 26) more [C34][C36].
- With the map, a removed docstring lowered reuse by 10 points and a large repository with decoys
  by 6; an opaque name did not lower it by 10 points [C37][C53].

![Stage A': reuse share by condition and model, helper in a sibling module](paper/figures/fig2-stage-a2.png)

Paper: [`paper/paper.md`](paper/paper.md). Short findings: [`FINDINGS.md`](FINDINGS.md).

## Why
Most real repositories already contain small helpers with rules
specific to the project of their own: a duration format, a rounding rule for money, a way to normalise
identifiers. When a coding agent writes a second copy of such a helper
instead of calling the existing one, the tests may still pass, but the
project now has 2 versions of one rule, and the next change will update
only one of them. We want to know which things a developer controls (where
the helper sits, what it is called, whether it has a docstring, how large
the repository is, a line in `CLAUDE.md`) make Claude Code reuse the helper,
how this differs across Claude tiers, and whether a duplicate comes from not
finding the helper or from finding it and writing a new one anyway.

## Prior work
Searched on 2026-12-19 in 2 rounds (card recon, then a deep check: forward
citations, preprints from the last 6 months, neighbouring fields, tools).
Every query is in `SEARCH-LOG.md`. Nothing found closes the question; the
pieces exist separately.

**Closest by design.** Zhu et al. (2026), "Precedent or Intent? What Coding
Agents Follow When Evolving Existing Code", arXiv:2610.38244. Claude Code
(Sonnet-4-6, Opus-4-8) and Codex CLI in a repository built for the study, 15 runs
per cell, outcomes checked by hidden tests and a classifier. They control how
many files carry a precedent and which files: 3 local files give 347/360
adoption, 3 files in a sibling resource give 13/360 (pooled over the 4
agents). A written rule in `CLAUDE.md`/`AGENTS.md` and the same rule in the
task both gave 60/60; the authors note this cannot show equivalence. The
outcome is which of 2 equally correct conventions the agent follows, not
whether it calls an existing function; names, docstrings, repository size and
decoys are not varied, and location is confounded with how related the file
is to the task (the authors say so).

**Reuse and duplication by coding agents.**
- Ma, Wang et al. (2026), RepoReuse, arXiv:2609.35357 (v1, work in progress;
  code and tasks Apache-2.0). Chains of tasks over several turns, `mini-SWE-agent` and OpenCode,
  models from the GPT, DeepSeek, Qwen and GLM families; reuse of repository functions and the
  share of chains with a duplicate grow worse over turns, tests do not notice.
  An interface list helps, full source does not. No Claude; visibility of the
  target is not varied; the delivery prompt asks for reuse in every condition.
  Their "reuse" check is a name match in value position, not a call graph.
- Orlanski et al. (2026), LibraryDesignBench, arXiv:2609.36730: agents using a
  library rewrite what it already offers; in one appendix (a GPT model) symbols
  are split into "not seen / seen but not used / used" while the prompt
  wording varies. Claude Opus 5.5, Opus 5 and Sonnet 5 appear as library users
  in `mini-SWE-agent`, without visibility factors.
- `reuse-aware-agent` (GitHub, 2026, not reviewed): Claude Haiku 5.5 in
  `mini-SWE-agent` on 30 tasks from `SWE-bench Verified`; a list of 5 existing
  functions in the task text did not raise reuse.
- `reporeuse-map-intervention` (GitHub, 2026, not reviewed; the author calls it
  preregistered, but the plan was committed together with the results): a
  function map in the turn prompt raised reuse for one small GPT model.
- Orlanski et al. (2026), SlopCodeBench, arXiv:2603.24755; Huang et al.
  (2026), "More Code, Less Reuse", arXiv:2601.21276; Liang et al. (2026),
  SpaghettiCodeBench, arXiv:2612.25624; Heiner et al. (2026), sudo L7,
  arXiv:2611.30517 (a case of Opus 5.5 rebuilding an existing feature):
  duplication in agent code, observed rather than controlled.

**How agents find code, and what they do after finding it.** `SWE-agent`
(Yang et al., 2024) separates "never opened the file" from "opened it but
missed the place"; TrajEval (Kim et al., 2026, arXiv:2603.24631), ContextBench
(Li et al., 2026, arXiv:2602.05892) and Fan et al. (2026, arXiv:2609.20804)
follow what the agent retrieved step by step and whether it used it. All of
this is on bug fixing,
with the target's visibility left as it is. Mohammadi et al. (2026,
arXiv:2608.16630) run Claude Code on 4 Claude tiers and vary the distance
to a given fact, but the task is migration, not reuse.

**Names, docstrings, decoys, context.** Without an agent, code retrieval
leans on identifier names (SACL, arXiv:2506.20081; RADAR, arXiv:2211.15844),
and so does code understanding (Le et al., arXiv:2510.03178); docstrings did not raise
dependency calls in RepoExec (arXiv:2406.11927). Stale versions of a helper
in context pull completions towards the old version (Weng et al.,
arXiv:2605.14478). Assogba and Ren (arXiv:2407.21049) control the position of
a function and distractors for code completion without tools. DevEval,
EvoCodeBench and RepoExec observe, but do not control, where dependencies sit.

**Instruction files.** Gloaguen et al. (arXiv:2602.11988), McMillan
(arXiv:2605.10039), Khatri (arXiv:2607.27250), Lulla et al.
(arXiv:2601.20404) and Xu and Wu (arXiv:2610.30571) measure success,
adherence, efficiency or conflicts with code for `CLAUDE.md`/`AGENTS.md`;
none measures reuse of an existing function. Mettu (Zenodo, 2026), in 4
preregistered randomized studies on Claude Code, found that no wording factor
of instruction files (a reason, MUST, emphasis, position) moved compliance on
average after correction; the study is about following rules, not reuse.

**People.** Developers who first wrote their own code and later replaced it
with a library method often had not known the method existed (Xu et al., EMSE
2020). Clone detectors find almost none of the
independent implementations of one specification (Juergens et al., CSMR
2010), which is why we check duplicates by running code.

**Not found** (searched as logged in `SEARCH-LOG.md`): an experiment where, for
an agent with tools, the distance to an existing helper, its name, its
docstring, or the size of the repository with similar decoys is
controlled and the outcome is whether the agent calls it; reuse measured
across Claude tiers in one harness; a controlled effect of a `CLAUDE.md` hint
on reuse; the split "did not find" against "found and rewrote" under
controlled visibility.

**What we add.** Controlled visibility of one helper (distance, name,
docstring, size with decoys) and a `CLAUDE.md` hint, on 4 Claude tiers in
Claude Code, with reuse judged by code in 3 ways (call edge, mutation of the
helper's rule, differential testing against the helper) and the tool trace
used to say whether a duplicate came from not finding the helper or from
writing a new one after reading it.

**What we do not claim as new:** that AI code and agent pull requests contain
more duplication; that agents reinvent functions and tests do not notice;
that reuse falls over a task that runs over several turns; that an interface map helps more
than full source; that dependencies in other files are called less often; that
distant functions hurt code completion; that names matter for code retrieval;
that syntactic clone detectors miss semantic clones; that placement of
examples and rules in `CLAUDE.md` steer Claude Code's choice of convention;
splitting agent failures by stage (search, then reading, then editing).

## Method
Fixed in `CRITERIA.md` before the first run; changes after data are in its dated sections and in
Section 3.7 of the paper.

Small Python repositories generated from a seed, 20 families of helpers whose rule has a detail
that is not common knowledge (the quirk, drawn by the seed); names and values are random, so
the tasks are not in training data. A task of 1 turn names the file to edit and never the
helper; a ceiling control names it. 2 task types: spec (the text states the whole rule, so any
correct implementation passes) and conv (the text asks for the project's format, so only the
helper's behaviour passes). Claude Code runs headless (`claude -p`) from a clean folder. Factors:
distance (same file, sibling module, 4 or more directories deep), name (telling, opaque),
docstring (present, absent), size (about 10 files, or about 300 files with 2 decoys), `CLAUDE.md`
(none, a line asking to search for existing functions and call them, a signature map, the named
rule), task type, model (4 Claude models). Stages: pilots P0 to P3, stage A (baseline in the
named file), stage A' (baseline in a sibling module with the map), stage B (interactions,
exploratory), a repeat on a later day. All outcomes are judged by code: hidden tests outside the
working folder; a mutation of the helper's rule that flips the tests (the oracle); the
RepoReuse name rule and a PyCG call edge as agreement checks; own copies by behaviour on 200
generated inputs (Hypothesis) and by syntax tree (jscpd); the tool log (did the agent search
for, see or read the helper's file before writing).

## Reproducibility
**Where things run.** Sessions run on a Windows 10 laptop (Python 3.10.11) from the clean folder,
through the Claude Code CLI under 1 subscription account (`src/run.py`, which starts the CLI
through `src/claude_cli.py` under the account of the calling shell; settings in
`results/cli-settings.json`). Evaluation and analysis run on a Linux server with 7 GB of memory:
Python 3.12.3, numpy 2.5.5, scipy 1.18.1, hypothesis 6.177.1, pycg 1.0.0, pytest 9.2.0,
matplotlib 3.11.2, jscpd 5.4.4, R 4.5.3 with lme4 2.0.6.

**Runs.** Dates and CLI versions of each stage, with its models and seeds, are in the table of Section 3.3 of the
paper and in `results/review-numbers.json` (`per_stage`). Model identifiers:
`claude-haiku-5-5`, `claude-sonnet-5-5`, `claude-opus-5-5`, `claude-fable-5-2`. Summed session
time: P2 0.3 h, P3 0.4 h, A 10.2 h, A' 23.8 h, B 5.6 h, repeat 2.0 h (3 sessions in parallel).

**Context.** `results/context-check.json` lists every instruction and settings file the CLI could
read at user level, so it marks the folder "not clean": it lists the instruction file of another
account, which the session account does not read (its config folder is separate), and the
session account's own file. Sessions read only project settings (`--setting-sources project`),
and pilot P1 checked that the account's file is not loaded (`results/p1.json`). The size of the
first request for each stage and model at each hint level (`results/review-numbers.json`,
`first_request_tokens`) stays the same in every stage, while the account's file grew from 0 to
2 122 bytes during the study.

**Commands behind the numbers.**

| numbers | command (from the topic folder) | output |
|---|---|---|
| P0 | `python -I src/p0.py --out results/p0b --jobs 4` | `results/p0b/summary.json`, `oracles.json` |
| sessions of a stage | `python -I src/run.py --stage <p2,p3,a,a2,b,rep> --jobs 3` | `out/<stage>/` (not in git) |
| outcomes | `python -I src/evaluate_runs.py --stage <stage> --jobs 4` | `out/<stage>/eval.jsonl` |
| P3 and the A' design | `python -I src/analyze_p3.py` | `results/p3-summary.json`, `a2-design.json` |
| stages A, A', repeat | `python -I src/analyze.py --stage <a,a2,rep>` (sensitivity: `--exclude-blocks ... --tag=-...`) | `results/<stage>/analysis*.json`, `sessions*.csv` |
| H6 mixed model | `Rscript src/h6.R results/a/sessions.csv results/a/h6.json` | `results/a/h6.json` |
| stage B | `python -I src/analyze_b.py`; `Rscript src/b.R results/b/sessions.csv results/b/glm.json` | `results/b/` |
| numbers asked in review | `python -I src/review_numbers.py` | `results/review-numbers.json` |
| figures | `python -I src/figures.py` | `paper/figures/` |
| reference list and public text of the paper | `python -I src/public_paper.py [--site <file>]` | References in `paper/paper.md` |

The analysis is deterministic (seed 20261219, 10 000 draws); the science review reran it and got
the committed files byte for byte. Intervals are 95% bootstrap intervals over the 20 families,
which are the clusters; p values are sign flip tests on family sums, Holm over the primary
contrasts of a stage and H6.

**Licences.** Code and text of this topic: see `LICENSE`. `src/vendor/reporeuse_reuse.py` is the
RepoReuse function, Apache-2.0 (`src/vendor/LICENSE-RepoReuse`). No data from others is used.

## Log
- 2026-12-19: question and a search of prior work (`SEARCH-LOG.md`); criteria fixed in
  `CRITERIA.md` before any model call; the generator and the evaluation, then pilots P0 to P2.
- 2026-12-20: material review (`reviews/01-material.md`).
- 2026-12-19 to 12-22: stage A; pilot P3; stages A' and B.
- 2026-12-23: the repeat; science review in 2 rounds (`reviews/02-science.md`), style review and a
  test with a fresh reader; findings written, the topic closed and the repository made public.
- 2026-12-24: release v1.0.0 archived on Zenodo, concept DOI 10.5281/zenodo.25581531; the repository is archived
  in Software Heritage; paper page and PDF at https://dimhold.by/papers/helper-reuse/.
