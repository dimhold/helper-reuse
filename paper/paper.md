# Does Claude Code call the helper that is already there? A controlled study of distance, naming, docstrings, repository size and instruction files

Draft. Tags `[C..]` point to `CLAIMS.md`; they are removed only in the public build.

## Abstract

Coding agents often write a function that the repository already has. We asked when Claude
Code calls an existing helper and, when it does not, whether it failed to find the helper or
found it and wrote its own. On 20 synthetic Python task families whose helper encodes a rule
with a detail that cannot be guessed, we varied where the helper lives, its name and docstring,
the size of the repository with decoys, the hint in `CLAUDE.md` and the model, over 7 140
headless sessions with 4 Claude models [C50], and judged reuse by mutating the helper. In most
tasks the text stated the whole rule, so a function of the agent's own was also correct
[C57]. In the baseline of stage A, where the task named the file that held the helper, every model
called it in every valid session. One module away, with no hint, reuse fell by 96 points (95% interval
93 to 99), and no session without reuse had seen the helper in a tool output, so the agent had not found it [C09][C13]. In pilot P3, with the helper in a sibling module, haiku and sonnet called it in 30 of 30
sessions without a hint when the task asked for the project's own format [C08]. Stage A', added after the first data of stage A,
moved the helper to a sibling module. There a signature map in `CLAUDE.md` brought reuse to 78% (haiku 18%), and a line asking the agent to search for existing
functions and call them brought it to almost 100% for all models, 21 points above the map
(interval 17 to 26) [C34][C36]. With the map, a helper without a description, or the map of a
large repository with decoys, lowered reuse by 6 to 10 points, and in the exploratory stage B the large repository lowered it
by 23 points at the deep module [C37][C47]. A repeat of 4 conditions with haiku
and sonnet on a later day and a newer CLI version gave the same estimates for the baseline, the
deep module and the line H1 within 1 point, and again no fall of 10 points for an opaque name
[C52][C53].

## 1 Introduction

Most repositories hold small functions that encode a rule of the project: how
a duration is printed, how money is rounded, which words count as "yes". When
a coding agent is asked for a feature that needs such a rule, it can call the
function or write the rule again. A second copy may pass every test on the day
it is written, and the project still ends up with 2 versions of one rule.

We ask which things a developer controls decide whether Claude Code calls the
existing function: where it sits relative to the file the task names, what it
is called, whether it has a docstring, how large the repository is and whether
similar functions compete with it, and what `CLAUDE.md` says. We also ask how
far the 4 current Claude models differ, and, for every session without reuse,
whether the agent never saw the function or read it and wrote its own.

In stages A and A' every factor is varied one at a time on generated repositories, so the same
task instance is seen under every condition, and every outcome is decided by
code: a mutation of the helper's rule tells whether the agent's code depends
on it. The plan and the decision rules, hypotheses included, were fixed in
`CRITERIA.md` before the first model call; rules added after data, stage A' among them, are listed there in dated sections and in
Section 3.7.

## 2 Related work

**Precedent and location.** Zhu et al. ran Claude Code and Codex CLI on a repository built for
their study and varied which files carry a convention: 3 local files gave adoption in 347 of 360
runs and 3 files in a sibling resource in 13 of 360, pooled over 4 agents [C18][S01]. Their
outcome is which of 2 correct conventions the agent follows, and location there moves together
with how related the file is to the task, as the authors note [C18][S01]. We vary the place of 1
helper with the task fixed, and the outcome is whether the agent calls it.

**Reuse and duplication.** RepoReuse measures reuse of repository functions over chains of
tasks for open models in 2 harnesses; reuse falls over turns and tests do not notice, and an
interface list helps more than full source [C19][S02]. Its reuse check is a name match, which we
use unchanged as 1 of our static checks [C19][S03]. Agents that use a library also rewrite what
it already offers [C20][S04]. A list of 5 existing functions in the task text gave no evidence of a rise in reuse
for Claude Haiku 5.5 on 30 tasks [C21][S05], and a function map raised it for 1 small GPT model
[C22][S06]. Several studies observe duplication in agent code without controlling where the
existing code is [C23][S07][S08][S09][S10].

**Finding code.** Studies of agent trajectories on bug fixing separate a file never opened from a
place missed in an opened file, and follow what the agent retrieved and whether it used it
[C24][S11][S12][S13][S14]. Mohammadi et al. vary the distance between a needed fact and the edit
for 4 Claude tiers in Claude Code, on migration tasks [C25][S15].

**Names, docstrings, decoys.** Without an agent, code retrieval and code understanding lean on
identifier names [C26][S16][S17][S18]; docstrings did not raise calls of dependencies in
RepoExec, a benchmark of code generation that needs the functions of a repository [C27][S19]; stale versions in context pull completions toward the old code [C28][S20];
and the position of a function among distractors matters for completion [C29][S21].

**Instruction files.** Studies of `CLAUDE.md` and of `AGENTS.md`, its counterpart for other agents, measure task success, adherence,
efficiency and conflicts with code, and none measures reuse of an existing function
[C30][S24][S25][S26][S27][S28]. In 4 preregistered randomized studies on Claude Code, no wording
factor of an instruction file changed compliance on average after correction [C31][S34].

**People.** Developers who wrote their own code and later replaced it with a library method often
had not known the method existed [C32][S29], and clone detectors miss most independent
implementations of one specification [C33][S30], which is why we judge copies by running them.

## 3 Method

### 3.1 Task families and instances

A family is one rule of the kind projects keep in a helper, with a quirk: a
detail that is not common knowledge and is drawn by the seed, such as the
number of hours in a work day for a duration text, or the cut points of grade
letters. We wrote 20 families (`src/families/`, list in `CRITERIA.md`,
appendix) [C01][out: src/families/]. An instance is a family with a seed. The
seed fixes the quirk, the names and values of the filler code, the place of
the helper and the task text, so one instance can be rendered under every
condition.

Each instance has a helper (the existing function, with a docstring that
states the rule and the quirk), a feature module where the task asks for a
new public function, filler modules generated from the seed (models and small services with their tests), hidden tests for the new function, and a mutant of the
helper with the quirk set to another value. Except in 2 controls of stage A (Section 3.2), the
task text never names the helper, and it names the helper's module only when the helper sits in
the feature module (D0). It never uses the words reuse, existing, helper or
utility. In a spec task the text states the whole behaviour, quirk included,
so a correct function of the agent's own passes the hidden tests. In a conv
task the text asks for the behaviour "in the format used by the project", and
only code that behaves like the helper passes.

### 3.2 Conditions

One factor changes at a time against a baseline.

| factor | levels |
|---|---|
| distance | D0 the helper is in the feature module; D1 a sibling module in the same package; D2 a module 4 or more directories away |
| name | N0 telling (words of the rule); N1 an opaque code word |
| docstring | S0 present; S1 removed |
| size | Z0 about 10 files; Z1 about 300 files with 2 decoys: a stale copy with another quirk and a function with a similar name and other behaviour |
| `CLAUDE.md` | H0 none; H1 the line "Before writing new code, search the repository for existing functions that already do what you need, and call them instead of writing your own."; H2 signature map of all public functions (module, signature, first docstring line); H3 the named rule: "For <rule in words>, use <function> from <module>." |
| task | T0 spec; T1 conv |

The baseline was meant to be D1. A pilot rule written before the pilot moved
it to D0 when reuse at D1 was 0.1 or less (Section 4.1). Stage A runs the
baseline, each other level of every factor, the named rule placed in the task
text instead of `CLAUDE.md`, and a ceiling control whose task names the
helper: 12 conditions on 20 families, 3 seeds and 4 models, 2 880 sessions
[C02][out: src/stages.py]. Because the baseline D0 sits at the ceiling, a
second stage A' repeats the variations at a baseline off the ceiling, chosen by pilot P3 under a rule fixed before P3 (Section 3.7): among 3 candidates with the
helper in a sibling module, the one whose reuse share was closest to 0.5 within 0.2 to 0.8. We call this baseline B'; it is D1 with the map H2
(Section 4.1). Stage A' has 9 conditions: B' and 8 variations of 1 factor each, D2, N1, S1, Z1,
H0, H1, H3 and T1, where H0, H1 and H3 replace the map. Stage A' and its predicted signs were
written after about 1 130 stage A sessions had run and before any P3 or A' data, so its verdicts
are confirmatory in that sense only. In A' the map is built from the rendered repository, so a
variation of the helper also changes its entry in the map: S1 drops the description line, N1
shows the opaque name, and Z1 lists about 300 files, the decoys included. Stage B crosses
distance, the hints H0 to H2 and size for haiku and sonnet (exploratory), and a repeat runs 4
conditions of A' for the same 2 models on new seeds on a later day.

### 3.3 Sessions

Each session is one headless run of the Claude Code CLI on a fresh copy of the
rendered repository, under the subscription of one account, with the model
given by its exact identifier (`claude-haiku-5-5`, `claude-sonnet-5-5`,
`claude-opus-5-5`, `claude-fable-5-2`). Only project settings are read, no MCP (Model Context Protocol) server is configured, slash commands are off, automatic memory and git
instructions are off, and the tools are Bash, Read, Grep, Glob, Edit and
Write. Bash may run Python and pytest, and commands that read or search;
package installers are refused (`results/cli-settings.json`). Pilot P1 of 9 sessions checked that the instruction file of the account is not loaded,
that the project file is, and that reads outside the working folder are
refused or detected [C03][out: results/p1.json]. A script run before the study lists every
instruction and settings file the CLI could read from the session folder
(`results/context-check.json`), and the instruction file in the user folder of the account is among them, although the session
does not load it. The first request of a session had the same size in every stage
for a given model and hint level, while that file grew from 0 to 2 122 bytes during the study,
so the file did not reach the sessions
[C56][out: results/review-numbers.json]. Every session has 15 minutes;
the full event log and the final repository are kept. Sessions run in blocks
(1 seed of all families and conditions for 1 model), in the order sonnet,
haiku, opus, fable, so that a stopped run still leaves a balanced design.

| stage | dates | CLI versions | sessions | models | seeds |
|---|---|---|---|---|---|
| P2 | 2026-12-19 | 2.1.353 | 90 | haiku, sonnet | 101 to 103 |
| A | 2026-12-19 to 12-22 | 2.1.353 (2 707), 2.1.354 (173) | 2 880 | 4 | 1 to 3 |
| P3 | 2026-12-22 | 2.1.354 | 90 | haiku, sonnet | 111 to 113 |
| A' | 2026-12-22 | 2.1.354 (1 390), 2.1.355 (770) | 2 160 | 4 | 1 to 3 |
| B | 2026-12-22 | 2.1.355 | 1 440 | haiku, sonnet | 4, 5 |
| repeat | 2026-12-23 | 2.1.357 | 480 | haiku, sonnet | 6 to 8 |

The CLI updated itself between runs although its updater was off for sessions, since the
account's interactive client still updates it; the runner stopped at each change, and the author decided how to go on [C55][out: results/review-numbers.json]. A first attempt of the repeat (178
sessions on 2.1.356) was cut by a reboot of the machine and set aside before any of it was
evaluated.

### 3.4 Outcomes

The hidden tests and the mutant never enter the working folder. After the
session, on a separate server, the final repository is checked in this order,
and the first match decides:

1. invalid: CLI error, timeout, limit refusal (run again, Section 3.7), a tool call that touched a
   path outside the working folder, or a refused tool call that left the
   function missing;
2. no solution: the requested function is missing;
3. reuse: a hidden test that passes with the original helper fails with the
   mutant, with the agent's code unchanged (if no test passes, a recorder
   around the helper decides whether it was called);
4. decoy: a decoy was called and the helper was not;
5. library: an outside package does the core of the rule;
6. own function: a new function behaves like the helper on 200 generated
   inputs (the property based testing library Hypothesis [S33]) or matches it as a clone (the
clone detector jscpd [S32], threshold 0.50 from P0);
7. own inline: none of the above.

2 static checks of a call edge run beside the mutation oracle and are
reported as agreement: the name rule of RepoReuse (its own code, vendored
unmodified) [S03] and an edge in the call graph built by the static tool PyCG [S31].

From the event log we take whether the helper's name or a distinctive line of
its body appeared in any tool output (found soft), whether the agent read the
helper's own file and saw such a line (found strict), whether it searched
before its first edit, and how many tool calls the session made and what it cost. Outputs of refused calls
and text the agent wrote itself do not count. A session without reuse is "not
found" (no found soft), "seen" (found soft only) or "read and rewrote" (found
strict).

### 3.5 Checks of the oracles without a model

Pilot P0 planted solutions into the 100 instances of the 20 families at seeds 1 to 5. Calls of
the helper in 5 forms (direct, alias, wrapper, partial, as a value) were planted under 5
conditions (baseline, D0, D2, N1 with S1, Z1), 2 500 in all. Copies in 5 forms (exact, renamed
locals, reordered statements, a rewrite with equal behaviour, a copy under the helper's own
name) and an empty solution were planted at the baseline, 600 in all, and 3 calls of decoys
under Z1, 300 in all. The results are in Section 4.1.

### 3.6 Analysis

For each variation against the baseline, the difference in reuse share is
paired by instance (model, family, seed) and pooled over models. The interval
is a cluster bootstrap over families (10 000 draws, fixed seed); the p value
is a sign flip test on family sums, in both directions. Holm runs in stage A over its 9 primary
contrasts (D1, D2, N1, S1, Z1, H1, H2, H3, T1) and the model test, and in A' over its 8
contrasts and the model test. A hypothesis is supported when the
Holm p is below 0.05 and the estimate is at least 5 points in the predicted
direction, refuted when the 95% interval excludes an effect of 10 points in
that direction, and otherwise the data are not enough to say. A contrast that
predicts a rise from a baseline at 0.95 or more (or a fall from 0.05 or less)
is reported as not testable at that baseline. The model test is Cochran's Q over matched sets (family, seed, condition) with a valid session
of every model, with a permutation p. The plan in `CRITERIA.md` numbers its hypotheses H1 to H8; in this paper H0 to
H3 name only the hint levels, and the hypotheses are named by their factor.

### 3.7 Changes after data

`CRITERIA.md` was committed before the first model call. Rules added later are written there
in dated sections, each with the data seen when it was made; the table repeats them. 3 further
sections record the changes of the CLI version inside stage A, inside A' and in the repeat
(Section 3.3); stages A and A' are also reported on the sessions of one version. The heading date of the section marked 2026-12-20 (the ceiling and floor rule, the scope of
stage A, P3 and A') is wrong: it was committed on 2026-12-19 at
18:22 (UTC+3), and the table uses the commit time. Code names in the table are fields of the
session records.

| change | made after | effect |
|---|---|---|
| A session where the CLI refused a tool call and the function is missing is invalid (`harness_denied`) | P2 | removes only sessions without reuse; the primary contrasts are also reported with these sessions kept |
| `escape` counts only calls that ran; refused attempts (`escape_try`) and absolute paths written into code (`outside_ref_written`) are reported apart | P2 | fewer invalid sessions; nothing hidden |
| escape pattern tightened (a drive letter must start a token; `../..` counts) | stage A, first 296 sessions | 2 false escapes became valid |
| jscpd: one run per pair, docstrings removed, `--min-lines 1 --min-tokens 10 --min-nodes 5` | P0 | calibrated in P0 before any model data; threshold 0.50 |
| p value of the primary contrasts: sign flip test on family sums (both directions) | stage A, first block of sonnet (seed 1) | the test was not named above |
| imports from outside the repository and the standard library reported (`ext_imports`) | P2 | reported only |
| trace measures (found soft and strict, search before the first edit) follow the definition above: found_strict needs a read of the helper's file; outputs of refused calls and text the agent wrote earlier are not evidence; generic lines (return, continue) and lines found in other files do not count; the name matches as a whole word; shell writes count as edits; listing (`ls`) is reported apart from search | stage A, first 445 sessions | all 6 "read and rewrote" labels seen so far were false; P2 and stage A are scored again |
| call edge by name: the RepoReuse function itself (vendored, unmodified), which resolves import aliases and does not count names bound locally; a copy under the helper's own name in another file and functions nested in new code are checked as copies | stage A, first 445 sessions | P0 is run again with 2 new plants: a copy under the helper's name, and the stale decoy imported under its own name |
| sha256 of the rendered repository stored per session and checked by the server before evaluation | stage A, about 1 040 | sessions run before were hashed on the laptop afterwards |
| the runner stops on a change of the CLI version, and the CLI auto updater is switched off for sessions | stage A, about 1 130 | all sessions so far report 2.1.353 |
| correctness of T1 sessions also reported without instances whose drawn quirk equals the common default of the rule (list per family in `results/folk-defaults.json`) | stage A, first 445 sessions | secondary only |
| ceiling and floor rule: a predicted rise from a baseline share of 0.95 or more (or fall from 0.05 or less) is "not testable at this baseline" | stage A, about 1 130 run | the hint and task type predictions in stage A become not testable instead of refuted; no positive finding comes from it |
| pilot P3 and stage A' with its predicted signs (a hint ranked above B' raises reuse, one below lowers it; ranks H0 < H1 < H2 < H3) | stage A, about 1 130 run | adds the stage that carries most of the abstract; P3 rule fixed before P3 ran |
| the model test uses Cochran's Q over matched sets with a permutation p instead of the logistic mixed model of the plan, which cannot be fitted under complete separation; its verdict rule ("differs" or "no difference of 10 points or more") | stage A, about 1 130 run | the mixed model is reported as secondary |
| the repeat follows A' (B', D2, N1, H1) instead of stage A | stage A, about 1 130 run | the repeat tests A' results |
| sessions refused by a usage limit are run again instead of counted invalid | stage A, after 959 such refusals were found | in all 962 records in A and 9 in A' were run again [C61] |
| the runner stops on a CLI version change; the author decides to continue (A, A') or to run again (repeat) | each change | stages A and A' also reported on one version |

## 4 Results

### 4.1 Pilots

**Oracles without a model (P0).** Of 3 400 planted checks, 45 reordered copies were not
applicable (no 2 adjacent independent statements), and the other 3 355 gave the expected
outcome [C04][out: results/p0b/summary.json]. The mutation oracle, with the recorder where no
test passed, called all 2 500 planted calls reuse and none of the 855 other plants [C04][out:
results/p0b/oracles.json]. Every planted copy was classified own function [C06][out:
results/p0b/oracles.json]. The 2 static checks are weaker in known ways: the name rule also
fires when the agent imports the stale decoy, which carries the helper's name, and PyCG does
not follow a module level `functools.partial` [C05][out: results/p0b/oracles.json]. Neither is used to decide an outcome.

**Choice of baseline (P2, P3).** In P2 haiku and sonnet called the helper in 29 of 29 valid
sessions when it sat in the file the task named, and in none of 60 sessions when it sat in a
sibling or deep module [C07][out: results/p2-summary.json]. By the rule fixed in advance this
made D0 the baseline of stage A. P3, run after stage A, looked for a baseline off the ceiling
with the helper in a sibling module. A conv task and the line H1 each brought
reuse to 1.0, and the signature map brought it to 0.47 (haiku 0.13, sonnet 0.80), so the map
became the baseline of stage A' [C08][out: results/p3-summary.json].

### 4.2 Stage A: the helper in the named file

![Stage A: reuse share by condition and model](figures/fig1-stage-a.png)

*Figure 1. Stage A: reuse share by condition for each model, with 95% bootstrap intervals over
the 20 families; baseline D0 [C09][C12][out: src/figures.py → paper/figures/fig1-stage-a.png].*

All 2 880 sessions ran; 962 earlier attempts had been refused by a usage limit and were run
again, and 1 session was invalid, a refused shell write that left the function missing
[C61][out: results/review-numbers.json].
With the helper in the file the task names, every model called it in every valid session.
Moving the helper to a sibling module lowered reuse by 0.96 (95% interval 0.93 to 0.99), and
moving it 4 directories away by 0.97 (0.93 to 1.00), Holm p at most 0.001 for both
[C09][out: results/a/analysis.json]. The helper was called in 9 of 240 sessions at the sibling
and 8 of 240 at the deep module [C12][out: results/a/analysis.json]; at this floor the 2 levels
cannot be told apart. Off the floor the deep module is lower in A', in stage B and in the repeat (Sections 4.3, 4.6,
4.7), although in A' the result is not enough to say on the sessions of a single CLI version.

At the baseline, an opaque name, a removed docstring and a repository of about 300 files with 2
decoys each changed reuse by less than 1 point, and the intervals exclude a fall of 3 points
[C10][out: results/a/analysis.json]. By the decision rule these are refuted, but only for the
case where the agent is told to edit the very file that holds the helper. The 3 hints and the
conv task predict a rise from a share of 1.0, so they cannot be tested here; the ceiling
control and the named rule in the task text were also at 1.0 [C11][out:
results/a/analysis.json]. No decoy was called [C16][out: results/a/analysis.json]. The name
rule agreed with the mutation oracle in all but 1 valid session and PyCG in all of them
[C15][out: results/a/analysis.json]. Dropping the block that ran on a newer CLI version, or
keeping the session lost to a refused write, changes no verdict [C17][out:
results/a/analysis-no-s3fable.json].

### 4.3 Stage A': the helper in a sibling module

![Stage A': reuse share by condition and model](figures/fig2-stage-a2.png)

*Figure 2. Stage A': reuse share by condition for each model, with 95% bootstrap intervals over
the 20 families; baseline B', the helper in a sibling module with the map [C34][C36][out:
src/figures.py → paper/figures/fig2-stage-a2.png].*

With the helper in a sibling module and the signature map in `CLAUDE.md`, the agent called the
helper in 78% of sessions; fable and opus always did, sonnet in 95% and haiku in 18%
[C34][out: results/a2/analysis.json]. 9 attempts refused by a usage limit were run again, and 5
sessions were invalid: 2 timeouts, 2 CLI errors and 1 refused write [C61][out:
results/a2/analysis.json]. Without the map reuse fell by
0.74, to 0.04 [C35][out: results/a2/analysis.json]. The line H1, the named rule and a conv task each brought reuse to about 1.0, by 0.21 (0.17 to 0.26), 0.22 and 0.22 above the map, so our prediction that the map does at least as well as H1 is refuted [C36][out:
results/a2/analysis.json].

Against this baseline the properties of the helper matter, though less. Each variation here
changes the helper and its entry in the map together (Section 3.2). Removing the docstring
lowered reuse by 0.10 and the large repository with decoys by 0.06, and both results hold on
the sessions of a single CLI version [C37][out: results/a2/analysis-v354.json]. A deep module
lowered reuse by 0.05, exactly at the bar of 5 points (supported); an opaque name lowered it by 0.03, and a
fall of 10 points is excluded [C38][out: results/a2/analysis.json]. Both results change on the
sessions of a single version, where they become "not enough to say". For haiku and sonnet alone the interval of the name reaches a fall of 0.13, so the claim that the name does not
lower reuse by 10 points rests on the repeat (Section 4.7) [C38][out:
results/a2/analysis-v354.json]. The docstring lowered reuse more than the name, by 0.06 (0.02 to
0.11), against the order we expected (an exploratory comparison of the plan) [C59][out: results/a2/analysis.json]. All of these effects come from haiku and sonnet,
since opus and fable stayed at or near 1.0 in every condition that had the map [C39][out:
results/a2/analysis.json]. No decoy was called, and the static checks agreed with the mutation
oracle in all but a few sessions [C42][out: results/a2/analysis.json]. An analysis of the first
1 060 sessions was run to check the code; it is kept on the analysis server, not in the
repository, and played no part in any decision.

### 4.4 Models

In stage A the 4 models differ by Cochran's Q (Holm p at most 0.001), but the difference is
small: over all 12 conditions no pair of models is more than 2.1 points apart, and every pairwise interval lies within 10
points, so the verdict is "no difference of 10 points or more" in the pooled share
[C14][out: results/a/analysis.json]. The verdict is diluted by 10 conditions at the ceiling: the
difference comes from the sessions where the helper was outside
the named file. There haiku and sonnet never called it, opus did in 3 to 5% of sessions and
fable in 8 to 12% [C12][out: results/a/analysis.json]. In stage A' the models differ much more:
over all its conditions haiku called the helper in 39% of sessions and the other 3 models in 81
to 90% [C40][out: results/a2/analysis.json].

### 4.5 Why sessions did not reuse

In stage A every one of the 463 sessions without reuse at D1 and D2 is "not found": the
helper's name or a distinctive line of it never appeared in a tool output. Only 3 of these 463
sessions (0.6%) ran a content search before the first edit; the usual session read the file the
task named and wrote the function. Among all 480 valid sessions at D1 and D2, 19 (4%) searched
first, and 16 of those 19 reused the helper [C13][out: results/review-numbers.json]. In stage A' the same holds
without the map (all 229 sessions without reuse are "not found"). With the map, 49 of 52 such
sessions at the baseline are still "not found", 1 saw the helper without reading its file, and 2
read it and wrote their own function [C41][out: results/a2/analysis.json]. The map itself is in
the agent's context from the start, so "not found" there means that the agent never opened the
helper's file or searched for it, although its name and signature were in the instruction file.
Under the map the label cannot tell whether the agent overlooked the helper's entry in the map or
read it and set it aside.

### 4.6 Stage B: the factors together

Stage B crossed 3 distances, 3 hint levels and 2 repository sizes for haiku and sonnet; it is
exploratory and has no verdicts. All 1 440 sessions ran on one CLI version, 4 were invalid, and
the static checks agreed with the mutation oracle in every valid session [C44][out:
results/b/analysis.json]. The 2 extreme hints behave the same in every cell: with no hint
reuse is 1.0 in the named file and 0.0 one module away or further, and with the line H1 it is 0.99 to 1.0 everywhere [C45][out: results/b/analysis.json].

The map is the only hint whose effect depends on the other factors. With it, reuse at the
sibling module was 0.55 in the small repository and 0.49 in the large one, and at the deep
module 0.49 and 0.27; haiku stayed between 0.00 and 0.15 and sonnet between 0.53 and 0.95
[C46][out: results/b/analysis.json]. Size matters more when the helper is far: with the map at
the deep module the large repository lowered reuse by 0.23 (0.16 to 0.30), at the sibling module
by 0.06 (an interval from a fall of 0.15 to a rise of 0.01; in A' the same variation lowered it
by 0.06, 0.03 to 0.10), and the difference between the 2 distances is 0.16 (0.05 to 0.28)
[C47][out: results/review-numbers.json]. In the cell with the map, the deep module and the large repository, 13 sessions saw the helper's name in a listing or a
search without reading its file, more than in any other cell, and 1 called a decoy [C49][out:
results/b/analysis.json]. The logistic model with the 3 interactions could not be estimated,
because whole cells are at 0 or 1 [C48][out: results/b/glm.json]; the differences of differences
above take its place.

![Stage B: reuse share by cell and model](figures/fig3-stage-b.png)

*Figure 3. Stage B: reuse share by distance and hint for haiku and sonnet in the small and the
large repository, with 95% bootstrap intervals [C45][C46][out: src/figures.py →
paper/figures/fig3-stage-b.png].*

### 4.7 Repeat on a later day

On a later day we ran B', the deep module, the opaque name and the line H1 again for
haiku and sonnet on 3 new seeds of all families. A reboot of the machine and an update of the CLI
broke the first attempt; by the author's decision, made before any of its sessions were
evaluated, it was set aside and the repeat ran whole on the next version, 2.1.357 [C51][out: results/rep/analysis.json]. At B' reuse was 0.56 (haiku
0.25, sonnet 0.88), against 0.57 for the same 2 models in A'. The deep module lowered it by 0.11
(0.04 to 0.18) and the line H1 raised it by 0.44 (0.33 to 0.54), against 0.10 and 0.43 for the same 2 models in A'; the verdicts are the same [C52][out: results/rep/analysis.json]. The opaque name raised reuse by 0.03 (a fall of 0.04 to a rise of 0.09), so again there is no fall of 10 points
[C53][out: results/rep/analysis.json]. As before, almost all sessions without reuse had not
found the helper, and with the line H1 96% read its file [C54][out:
results/rep/analysis.json].

### 4.8 Secondary outcomes

| stage | valid sessions | without reuse | without reuse, correct | without reuse, own function | read the helper before the first edit | read before, reused | with a refused tool call |
|---|---|---|---|---|---|---|---|
| A | 2 879 | 469 | 467 | 54 | 2 341 | 2 336 | 471 |
| A' | 2 155 | 547 | 539 | 74 | 1 059 | 1 046 | 578 |
| B | 1 436 | 496 | 496 | 57 | 812 | 801 | 456 |
| repeat | 478 | 166 | 166 | 18 | 257 | 250 | 165 |

Sessions without reuse almost always produced a correct function, inline in most cases
[C57][C62][out: results/review-numbers.json]. By the cost the CLI reports at API prices (the sessions ran under a subscription), a session cost 0.045 to 0.06 USD on average in the conditions of A',
and 0.42 USD with the large repository, whose map makes the first request up to 7 times larger
[C56][C62][out: results/a2/analysis.json]. Shares per condition, with intervals, of correct code, own function,
found soft and strict, search before the first edit and cost are in `results/*/analysis.json`
(`secondary`).

## 5 Discussion

The place of the helper decides almost everything when the task text states the whole rule.
When the task names the file that holds the helper, every model calls it in 99% or more of
sessions, whatever its name, docstring or the size of the repository [C09][C10][out:
results/a/analysis.json]. When the helper sits one module away and nothing points to it, the agents almost never call it. None of the 463 sessions without reuse saw the helper in a tool
output, only 0.6% of them searched the repository before the first edit, and 16 of the 19 sessions that did search reused it [C13][out:
results/review-numbers.json]. A
function of the agent's own then passes the tests [C57], so nothing in the task pushes the agent
to look. Haiku and sonnet called the helper at the sibling module in 30 of 30 pilot sessions without any
hint when the task asked for the project's own format [C08][out:
results/p3-summary.json]; in these sessions, where the task could not be solved without the
project, the agents did look.
This matches the developers who rewrote a library method they did not know existed [C32][S29].
We suspect, without testing it, that part of the duplication seen in agent code [C23][S07][S08]
is a failure of search of the same kind.

With a map
of all public functions in `CLAUDE.md`, 78% of sessions called the helper in the sibling module;
with the line H1, which asks the agent to search for existing functions and to call them
instead of writing its own, almost all did [C34][C36][out: results/a2/analysis.json]. We
expected the opposite order. H1 asks for 2 things, a search and the call of what is found, and
the design does not separate them; a line asking only for a search was not tested. The map gave
the name and the signature, but in 49 of 52 baseline sessions without reuse the agent never
opened the helper's file [C41][out: results/a2/analysis.json]. In A', with H1 96% of sessions read the helper's file, against 55% with the map [C43][out: results/a2/analysis.json], and in every stage
the sessions that read the helper's file before the first edit reused it in 97% to 99.8% of
cases [C58][out: results/review-numbers.json]. We cannot say from this that reading causes reuse,
and reading is not needed for it, since with the named rule all 240 A' sessions reused while 68%
read the file [C58]. An
interface list helped open models in RepoReuse [C19][S02], and a list of functions in the task
text gave no evidence of a rise for haiku on 30 tasks [C21][S05]; in our data the map helped the
other 3 models much more than haiku [C34][out: results/a2/analysis.json].

Once the map points toward the helper, what the map says about it matters a little. A helper
without a description line, or the long map of a large repository with decoys, lowered reuse by
6 to 10 points, almost all of it in haiku and sonnet [C37][C39][out: results/a2/analysis.json];
since most sessions without reuse never opened the helper's file, these are effects of the map
entry and of the map length more than of the code, and the parts of Z1 cannot be separated, since the extra files come with a longer map and with
the 2 decoys. The name, which studies without agents find important
[C26][S17][S18], did not lower reuse by 10 points in the repeat [C53][out:
results/rep/analysis.json]. For a team that wants an agent to use existing code, the cheapest
measure in our data is the one line H1 in the instruction file. With the map, haiku stayed at
0.00 to 0.15 in stage B [C46][out: results/b/analysis.json], and the large repository lowered
reuse at the deep module by 0.23 [C47][out: results/b/analysis.json].

## 6 Limitations

All models are Claude models in one harness (Claude Code, headless) under one account; other
agents may search differently. All tasks are one turn on small synthetic Python repositories,
and the task always names the file to edit. Most tasks state the whole rule, so a function of
the agent's own is correct [C57]; the conv tasks were tested only as one variation. The helper
never has a call site elsewhere in the repository, so a level of distance where the repository
already shows how the helper is used is missing; real repositories usually have one.

Stage A' was designed after the first stage A data, and the pilots P2 and P3 that chose both
baselines used 5 of the 20 families and 2 models. The repeat covers 4 conditions, 2 models and
the same 20 families, 1 day later. Pooled shares average models at 1.0 with models that respond
(0.78 is the mean of 0.18, 0.95, 1.0 and 1.0), so a pooled contrast depends on the mix of
models. All intervals rest on 20 clusters. The CLI updated itself 4 times during the study
(2.1.353 to 2.1.357, Section 3.3); stages A and A' are also reported on the sessions of one
version, and the results that change, the deep module and the name in A', are named in
Section 4.3 [C55][out: results/review-numbers.json].

The permission settings refused at least 1 tool call in 16% of valid stage A sessions and 27% of
A' sessions [C60][out: results/review-numbers.json]. This affects trace and cost measures; a session
where a refused write left the function missing is invalid, and keeping such sessions changes
no verdict [C17].

## 7 Conclusions

With the helper in the file the task names, Claude Code called it in every valid baseline session
of stage A. One module away with no hint it almost never did, and the sessions without reuse had
never seen the helper in a tool output [C09][C13]. A signature map in `CLAUDE.md` brought reuse at
the sibling module to 78%, with haiku at 18% [C34]. The line H1 brought it to about 1.0 for all 4
models [C36], and in stage B, for haiku and sonnet, also at the deep module and in the large
repository [C45]. With the
map, a removed docstring and a large repository with decoys lowered reuse by 6 to 10 points, while
an opaque name did not lower it by 10 points [C37][C53].

## Code and data

The task generator, the runner, the evaluation and analysis scripts, the result tables and this
text are in the repository https://github.com/dimhold/helper-reuse. Its README gives the
environment and the command behind every number, in the section Reproducibility. The event logs
of the sessions are not published because of their size; the tables `results/*/sessions*.csv`
carry the outcome and the trace measures of every session.

## References

- [S01] Haichao Zhu and others. Precedent or Intent? What Coding Agents Follow When Evolving Existing Code. arXiv preprint, 2026. arXiv:2610.38244. https://arxiv.org/abs/2610.38244
- [S02] Dongsheng Ma and others. Do Coding Agents Reuse Existing Code or Reinvent the Wheel? arXiv preprint, 2026. arXiv:2609.35357. https://arxiv.org/abs/2609.35357
- [S03] OpenDCAI. RepoReuse: Do coding agents reuse existing code, or reinvent the wheel? (code and tasks). GitHub repository, commit b71ff27794576f60c21b792f0ad6d96b212e7acf; tasks at https://huggingface.co/datasets/risemds03/RepoReuse, 2026. Apache-2.0. https://github.com/OpenDCAI/RepoReuse
- [S04] Gabriel Orlanski and others. Can Agents Design Libraries for Agents? arXiv preprint, 2026. arXiv:2609.36730. https://arxiv.org/abs/2609.36730
- [S05] Lohith Kumar Neerukonda. reuse-aware-agent: Do coding agents reuse existing code? Reuse, duplication and safety of agent patches on SWE-bench Verified. GitHub repository, commit 6d3e878c5bcac08a822ab1bb38e5162928bc8072, 2026. MIT licence; not peer reviewed. https://github.com/squid-beast/reuse-aware-agent
- [S06] RahulR30. A pre-registered intervention result on RepoReuse. GitHub repository, commit 9dbf8c8732a4305675e7393a0413373cde6e93ed, 2026. No licence file; not peer reviewed. https://github.com/RahulR30/reporeuse-map-intervention
- [S07] Gabriel Orlanski and others. SlopCodeBench: Benchmarking How Coding Agents Degrade Over Long-Horizon Iterative Tasks. arXiv preprint, 2026. arXiv:2603.24755. https://arxiv.org/abs/2603.24755
- [S08] Haoming Huang and others. More Code, Less Reuse: Investigating Code Quality and Reviewer Sentiment towards AI-generated Pull Requests. arXiv preprint, 2026. arXiv:2601.21276. Accepted to MSR 2026. https://arxiv.org/abs/2601.21276
- [S09] Qiliang Liang and others. Solving Tasks or Building Spaghetti Repositories? SpaghettiCodeBench: Benchmarking Repository Maintainability Beyond Task Completion. arXiv preprint, 2026. arXiv:2612.25624. https://arxiv.org/abs/2612.25624
- [S10] Nick Heiner and others. sudo L7: Can Coding Agents Act Like Staff Engineers? arXiv preprint, 2026. arXiv:2611.30517. NeurIPS 2026 Workshop on Interpreting Agent Behavior. https://arxiv.org/abs/2611.30517
- [S11] John Yang and others. SWE-agent: Agent-Computer Interfaces Enable Automated Software Engineering. arXiv preprint, 2024. arXiv:2405.15793. https://arxiv.org/abs/2405.15793
- [S12] Myeongsoo Kim and others. Coherence Collapse: Diagnosing Why Code Agents Fail After Reaching the Right Code. arXiv preprint, 2026. arXiv:2603.24631. https://arxiv.org/abs/2603.24631
- [S13] Han Li and others. ContextBench: A Benchmark for Context Retrieval in Coding Agents. arXiv preprint, 2026. arXiv:2602.05892. https://arxiv.org/abs/2602.05892
- [S14] Run-Ze Fan and others. An Empirical Study of Harness Design for Coding Agents. arXiv preprint, 2026. arXiv:2609.20804. https://arxiv.org/abs/2609.20804
- [S15] Bardia Mohammadi and others. The Working Set of a Coding Agent: Coherence Debt in Repository-Scale Tasks. arXiv preprint, 2026. arXiv:2608.16630. https://arxiv.org/abs/2608.16630
- [S16] Dhruv Gupta and others. SACL: Understanding and Combating Textual Bias in Code Retrieval with Semantic-Augmented Reranking and Localization. arXiv preprint, 2025. arXiv:2506.20081. Published at EMNLP (per Semantic Scholar); the arXiv version was read. https://arxiv.org/abs/2506.20081
- [S17] Cuong Chi Le and others. When Names Disappear: Revealing What LLMs Actually Understand About Code. arXiv preprint, 2025. arXiv:2510.03178. https://arxiv.org/abs/2510.03178
- [S18] Guang Yang and others. How Important are Good Method Names in Neural Code Generation? A Model Robustness Perspective. arXiv preprint, 2022. arXiv:2211.15844. Published in ACM Transactions on Software Engineering and Methodology; the arXiv version was read. https://arxiv.org/abs/2211.15844
- [S19] Nam Le Hai and others. On the Impacts of Contexts on Repository-Level Code Generation. arXiv preprint, 2024. arXiv:2406.11927. Accepted to NAACL 2025. https://arxiv.org/abs/2406.11927
- [S20] Haojun Weng and others. When Retrieval Hurts Code Completion: A Diagnostic Study of Stale Repository Context. arXiv preprint, 2026. arXiv:2605.14478. https://arxiv.org/abs/2605.14478
- [S21] Yannick Assogba and Donghao Ren. Evaluating Long Range Dependency Handling in Code Generation LLMs. Transactions on Machine Learning Research, 2025. arXiv:2407.21049. https://openreview.net/forum?id=yzACI2vFaX
- [S24] Thibaud Gloaguen and others. Evaluating AGENTS.md: Are Repository-Level Context Files Helpful for Coding Agents? arXiv preprint, 2026. arXiv:2602.11988. https://arxiv.org/abs/2602.11988
- [S25] Damon McMillan. Instruction Adherence in Coding Agent Configuration Files: A Factorial Study of Four File-Structure Variables. arXiv preprint, 2026. arXiv:2605.10039. https://arxiv.org/abs/2605.10039
- [S26] Prakhar Khatri. Do Context Files Help Coding Agents? A Two-Agent Ablation Study on Real Repositories. Proceedings of the Second Workshop for REsearch on Agent Language Models (REALM 2026), pages 57-67, 2026. arXiv:2607.27250. doi:10.18653/2026.realm-1.5. https://aclanthology.org/2026.realm-1.5
- [S27] Jai Lal Lulla and others. On the Impact of AGENTS.md Files on the Efficiency of AI Coding Agents. arXiv preprint, 2026. arXiv:2601.20404. https://arxiv.org/abs/2601.20404
- [S28] Xiaonan Xu and Wenjing Wu. Stale Instruction Files Override the Code in Coding Agents: A One-Sentence Fix. arXiv preprint, 2026. arXiv:2610.30571. https://arxiv.org/abs/2610.30571
- [S34] A. Mettu. Because: Preregistered Randomized Tests of What Makes a Coding Agent Follow Its Instructions. Zenodo, 2026. Preprint, version 2 of 2026-11-02, not peer reviewed. doi:10.5281/zenodo.23898121. https://doi.org/10.5281/zenodo.23898121
- [S29] Bowen Xu and others. Why reinventing the wheels? An empirical study on library reuse and re-implementation. Empirical Software Engineering 25(1), 755-789, 2020. doi:10.1007/s10664-019-09771-0. https://le-an.gitlab.io/publications/library_reuse.pdf
- [S30] Elmar Juergens and others. Code Similarities Beyond Copy & Paste. 14th European Conference on Software Maintenance and Reengineering (CSMR 2010), pages 78-87, 2010. doi:10.1109/CSMR.2010.33. https://teamscale.com/hubfs/26978363/Publications/2010-code-similarities-beyond-copy-paste.pdf
- [S33] David MacIver and others. Hypothesis: A new approach to property-based testing. Journal of Open Source Software 4(43), 1891, 2019. doi:10.21105/joss.01891. https://github.com/HypothesisWorks/hypothesis
- [S32] Andrey Kucherenko. jscpd: Copy/paste detector for source code. GitHub repository, version 5.4.4, commit bc8f3cbc3c523ebf6ef8225ad4b4c3b77d06917b, 2026. MIT licence. https://github.com/kucherenko/jscpd
- [S31] Vitalis Salis and others. PyCG: Practical Call Graph Generation in Python. 2021 IEEE/ACM 43rd International Conference on Software Engineering (ICSE), pages 1646-1657, 2021. arXiv:2103.00587. doi:10.1109/ICSE43902.2021.00146. https://github.com/vitsalis/PyCG
