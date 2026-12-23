# Search log: `helper-reuse`

`PRISMA-S` style (Rethlefsen et al. 2021): every search can be repeated. All
searches were run on 2026-12-19. "Found" is approximate where a search engine
gives no exact count. Queries were written in English unless marked RU. No
personal or project data went into any query.

Searches were done in 2 rounds: the recon for the backlog card (R0) and the
deep check at the start of the topic (R1: forward citations and recent
preprints; R2: neighbouring fields; R3: tools). Preprint window for R1:
2026-06-19 to 2026-12-19.

## R0. Recon (card)

| date | database / site | exact query | filters | found | selected | note |
|---|---|---|---|---|---|---|
| 2026-12-19 | web search | `GitClear AI code quality duplicated code copy/paste 2025 report` | none | ~10 | 1 | GitClear 2026 |
| 2026-12-19 | web search | `arXiv agentic pull requests GitHub code duplication maintainability study 2025` | none | ~10 | 1 | More Code, Less Reuse |
| 2026-12-19 | web search | `LLM code generation reuse existing repository functions reinvent the wheel benchmark` | none | ~10 | 1 | RepoReuse |
| 2026-12-19 | web search | `DevEval benchmark dependency recall repository-level code generation` | none | ~10 | 1 | |
| 2026-12-19 | web search | `EvoCodeBench dependency recall` | none | ~10 | 1 | |
| 2026-12-19 | web search | `distractor functions repository context LLM code generation similar function names misleading API selection` | none | ~10 | 1 | Assogba, Ren |
| 2026-12-19 | web search | `coding agent reimplements existing helper function instead of reusing codebase empirical study 2026` | none | ~10 | 1 | |
| 2026-12-19 | web search | `benchmark code reuse LLM agents repository utility functions duplicate implementation` | none | ~10 | 1 | |
| 2026-12-19 | web search | `SlopCodeBench; CrossCodeEval RepoBench retrieval; RepoQA search needle function` | none | ~30 | 3 | |
| 2026-12-19 | web search | `AGENTS.md context files impact coding agents` | none | ~10 | 2 | Gloaguen et al.; McMillan |
| 2026-12-19 | web search | `effect of identifier names misleading names on LLM code generation` | none | ~10 | 1 | When Names Disappear |
| 2026-12-19 | web search | `BigCloneBench evaluation clone detection tools recall precision NiCad SourcererCC; GPTCloneBench; jscpd PMD CPD` | none | ~30 | 3 | |
| 2026-12-19 | web search | `controlled experiment position of relevant function in context distance lost in the middle code` | none | ~10 | 1 | |
| 2026-12-19 | web search (RU) | `Хабр ИИ-агент дублирует код вместо переиспользования существующих функций; habr дублирование кода ИИ GitClear` | RU | ~20 | 0 | practice posts, no measurements |
| 2026-12-19 | web search | `code clones in LLM-generated code empirical study; differential testing detect reimplementation; ablation docstrings removed repository-level code generation` | none | ~30 | 2 | |
| 2026-12-19 | web search | `experiment varying helper function name clarity and file location; reuse existing functions Claude Code experiment CLAUDE.md` | none | ~20 | 1 | `map-intervention; one blog anecdote` |
| 2026-12-19 | arXiv API | `ti:reuse AND "coding agents"; "code reuse" AND LLM; "duplicate code" AND agents; reinvent AND coding` | all years | ~40 | 2 | |
| 2026-12-19 | Semantic Scholar API | `citations of RepoReuse` | | — | — | HTTP 429 |

## R1. Forward citations and recent preprints

| date | database / site | exact query | filters | found | selected | note |
|---|---|---|---|---|---|---|
| 2026-12-19 | Semantic Scholar API, citations | `arXiv:2609.35357 (RepoReuse)` | all | 0 | 0 | |
| 2026-12-19 | Semantic Scholar API, citations | `arXiv:2603.24755 (SlopCodeBench)` | all | 54 | 6 | retried after 429 |
| 2026-12-19 | Semantic Scholar API, citations | `arXiv:2601.21276 (More Code, Less Reuse)` | all | 10 | 2 | |
| 2026-12-19 | Semantic Scholar API, citations | `arXiv:2407.21049 (Assogba, Ren)` | all | 2 | 0 | |
| 2026-12-19 | Semantic Scholar API, citations | `arXiv:2605.20049 (SonarSource)` | all | 2 | 2 | |
| 2026-12-19 | Semantic Scholar API, citations | `arXiv:2602.11988 (Evaluating AGENTS.md)` | all | 56 | 8 | |
| 2026-12-19 | Semantic Scholar API, citations | `arXiv:2605.10039 (McMillan)` | all | 10 | 3 | |
| 2026-12-19 | OpenAlex, filter cites: | `RepoReuse; SlopCodeBench; Evaluating AGENTS.md; More Code, Less Reuse; Assogba, Ren; SonarSource; McMillan` | all | 1; 68; 153; 24; 10; 2; 25 | 1; 12 (with SlopCodeBench); 1; 0; 2; 4 | only citation of RepoReuse is the survey arXiv:2612.21569 |
| 2026-12-19 | Google Scholar | `"Do Coding Agents Reuse Existing Code or Reinvent the Wheel"` | all | — | — | captcha, no result |
| 2026-12-19 | Connected Papers | `RepoReuse title` | | — | — | needs a browser, no data |
| 2026-12-19 | arXiv API | `abs:"code reuse" AND (abs:agent OR abs:agents OR abs:LLM)` | submitted 2026-06-19..2026-12-19 | 8 | 1 | |
| 2026-12-19 | arXiv API | `abs:reinvent AND abs:"coding agent"` | same | 3 | 1 | |
| 2026-12-19 | arXiv API | `abs:"duplicate code" AND (abs:agent OR abs:LLM)` | same | 1 | 1 | GoodCodeBench |
| 2026-12-19 | arXiv API | `abs:"code duplication" AND (abs:agent OR abs:agents OR abs:LLM)` | same | 2 | 0 | |
| 2026-12-19 | arXiv API | `abs:reimplement AND abs:"coding agents"` | same | 6 | 0 | |
| 2026-12-19 | arXiv API | `abs:"existing functions" AND abs:"coding agent"` | same | 3 | 2 | Precedent or Intent |
| 2026-12-19 | arXiv API | `abs:"existing code" AND abs:reuse AND abs:agent` | same | 5 | 1 | |
| 2026-12-19 | arXiv API | `abs:"helper function" AND (abs:agent OR abs:LLM)` | same | 0 | 0 | |
| 2026-12-19 | arXiv API | `abs:"technical debt" AND abs:"coding agents"` | same | 9 | 2 | |
| 2026-12-19 | arXiv API | `abs:"AGENTS.md" OR abs:"CLAUDE.md" OR ti:"context files"` | same | 27 | 6 | |
| 2026-12-19 | arXiv API | `abs:"cursorrules" OR abs:"instruction files" AND abs:agent` | same | 25 | 3 | |
| 2026-12-19 | arXiv API | `abs:"repository awareness" OR abs:"codebase awareness"; abs:"API discovery" AND abs:agent; abs:"codebase context" AND abs:"coding agent"` | same | 5; 0; 0 | 0 | |
| 2026-12-19 | arXiv API | `abs:"Claude Code" AND abs:reuse` | same | 21 | 0 | KV cache, skills |
| 2026-12-19 | arXiv API | `abs:"code clones" AND abs:LLM` | same | 3 | 0 | |
| 2026-12-19 | arXiv API | `abs:reuse AND abs:"coding agents"` | same | 107 | 2 | `mostly KV-cache and skill reuse` |
| 2026-12-19 | arXiv API | `abs:duplication AND abs:"coding agents"; abs:duplicated AND abs:agent AND abs:code` | same | 11; 37 | 3; 2 | |
| 2026-12-19 | arXiv API | `abs:redundant AND abs:"coding agents"` | same | 23 | 2 | TRIM |
| 2026-12-19 | arXiv API | `abs:"reinventing" AND abs:code; abs:"utility functions" AND (abs:agent OR abs:LLM); abs:"existing utilities" OR abs:"existing helpers"` | same | 5; 30; 2 | 0 | |
| 2026-12-19 | arXiv API | `abs:"code search" AND abs:"coding agents" AND abs:grep` | same | 1 | 1 | Embeddings vs. Grep |
| 2026-12-19 | arXiv API | `abs:"codebase navigation" OR abs:"repository navigation"; abs:distractor AND abs:repository AND abs:code; abs:"identifier names" AND abs:agent; abs:docstring AND abs:"coding agent"` | same | 1; 1; 0; 1 | 0 | |
| 2026-12-19 | arXiv API | `abs:"maintainability" AND abs:"coding agents" AND abs:controlled` | same | 38 | 2 | |
| 2026-12-19 | arXiv API | `abs:"in-repository" AND abs:API AND abs:LLM; abs:"internal API" AND (abs:LLM OR abs:agent); abs:"long-horizon" AND abs:reuse AND abs:code` | same | 38; 2; 56 | 0 | |
| 2026-12-19 | arXiv API | `ti:slop AND abs:code` | same | 4 | 1 | |
| 2026-12-19 | arXiv API | `abs:"existing code" AND abs:"coding agents" AND abs:controlled` | same | 8 | 1 | Precedent or Intent |
| 2026-12-19 | arXiv API | `abs:"existing implementation" AND abs:agent AND abs:code; abs:"function reuse" OR abs:"reuse of existing functions"; abs:"reusing existing" AND (abs:LLM OR abs:agent) AND abs:code` | same | 7; 0; 7 | 0 | |
| 2026-12-19 | arXiv API | `abs:"code navigation" AND abs:agent; abs:"code search" AND abs:"Claude Code"; abs:"repository context" AND abs:"coding agents" AND abs:ablation; abs:"model scale" AND abs:"coding agent" AND abs:reuse` | same | 2; 1; 1; 0 | 0 | |
| 2026-12-19 | arXiv API | `abs:"dead code" OR abs:"redundant code" AND abs:agent; abs:abstraction AND abs:"coding agents" AND abs:reuse` | same | 12; 8 | 0 | |
| 2026-12-19 | arXiv listing | `cat:cs.SE, all of the last month, filtered by title/abstract words reus, duplicat, reinvent, reimplement, redundan, helper, existing code, CLAUDE.md, AGENTS.md, instruction file, context file, code search, clone` | 2026-11-19..2026-12-19 | 747 (~70 after filter) | 1 new | sudo L7 |
| 2026-12-19 | OpenReview API v2, notes/search | `coding agents reuse existing code; reinvent the wheel coding agent; code duplication coding agents; AGENTS.md context files coding agents; helper function reuse LLM` | all | capped counter | 0 | forums returned 403 |
| 2026-12-19 | Zenodo API | `"coding agent" reuse; "coding agent" duplicate; agent "existing helper"; "Claude Code" reuse existing function; "reinvent" "coding agent"; CLAUDE.md experiment reuse` | most recent | noise | 0 | relevant Zenodo preprints came through OpenAlex citations |
| 2026-12-19 | web search | `coding agent reuse existing helper function controlled experiment function name docstring file distance` | extended | 9 | 3 | |
| 2026-12-19 | web search | `"RepoReuse" coding agents benchmark reuse` | standard | 10 | 0 | |
| 2026-12-19 | web search | `Claude Code duplicates existing utility function instead of reusing study 2026 arXiv` | standard | 10 | 0 | blogs and issues only |
| 2026-12-19 | GitHub API | `OpenDCAI/RepoReuse; reporeuse-map-intervention; squid-beast/reuse-aware-agent; SprocketLab/librarydesignbench (metadata, README, code, licence)` | | 4 | 4 | |
| 2026-12-19 | HuggingFace API | `datasets/risemds03/RepoReuse` | | 1 | 1 | licence, access |

## R2. Neighbouring fields

| date | database / site | exact query | filters | found | selected | note |
|---|---|---|---|---|---|---|
| 2026-12-19 | web search | `LocAgent code localization graph-guided LLM agents` | none | ~10 | 1 | |
| 2026-12-19 | web search | `analysis of coding agent trajectories tool calls grep find read file localization accuracy SWE-bench` | extended | ~10 | 3 | |
| 2026-12-19 | web search | `Claude Code trajectories empirical study tool usage traces stream-json analysis arXiv 2026` | extended | ~9 | 3 | |
| 2026-12-19 | web search | `identifier renaming obfuscation effect on LLM code generation calling existing functions API usage` | extended | ~10 | 0 | only comprehension studies |
| 2026-12-19 | web search | `distractor functions similar APIs repository-level code generation wrong API selection hallucinated API benchmark` | extended | ~10 | 2 | |
| 2026-12-19 | web search | `repository map signatures vs full code context coding agent controlled experiment AGENTS.md CLAUDE.md effect behavior` | extended | ~10 | 2 | |
| 2026-12-19 | web search | `why developers reimplement existing functionality reinventing the wheel empirical study code reuse internal API discoverability` | extended | ~10 | 1 | Xu et al. 2020 |
| 2026-12-19 | web search | `functionally similar code Type-4 clones in real projects empirical study prevalence` | none | ~10 | 1 | |
| 2026-12-19 | web search | `coding agent fails to find relevant code vs finds but ignores trajectory analysis "viewed" gold file SWE-bench failure taxonomy` | extended | ~9 | 4 | |
| 2026-12-19 | web search | `effect of function names and docstrings on LLM code search retrieval agent identifier naming quality controlled experiment` | extended | ~9 | 1 | SACL |
| 2026-12-19 | web search | `coding agent reuse existing helper function experiment naming location docstring Claude arXiv 2026` | extended | ~10 | 1 | |
| 2026-12-19 | web search | `misleading function names LLM code generation calls wrong function semantic mismatch name behavior experiment` | extended | ~10 | 3 | |
| 2026-12-19 | web search | `Aider repository map tree-sitter signatures evaluation benchmark effect repo map` | none | ~10 | 1 | documentation only |
| 2026-12-19 | web search | `SWE-Explore; "Code similarities beyond copy & paste"; Kawrykow Robillard redundant code; "Why reinventing the wheels"; AGENTS.md efficiency; "Hidden in Plain Sight" instruction stacks; How developers search for code; TraceLab` | none | ~90 | 8 | title lookups |
| 2026-12-19 | web search | `decoy functions similar names repository benchmark LLM agent selects wrong helper function near-duplicate distractor code retrieval robustness` | extended | ~9 | 1 | |
| 2026-12-19 | web search | `"How Important are Good Method Names in Neural Code Generation"; What to retrieve for effective retrieval-augmented code generation; LMR-Bench cross-file retrieval error` | none | ~30 | 4 | |
| 2026-12-19 | web search | `ablation removing docstrings comments repository coding agent SWE-bench performance effect documentation` | extended | ~9 | 1 | |
| 2026-12-19 | web search | `signatures-only skeleton context versus full source code repository-level code generation ablation function signatures` | none | ~10 | 1 | |
| 2026-12-19 | web search | `arXiv 2026 code reuse coding agents duplicate helper controlled experiment Claude Code "reuse"` | extended | ~10 | 1 | Precedent or Intent |
| 2026-12-19 | web search | `Cursor blog semantic search; "Code Comments as an Alignment Surface"; Anthropic Claude Code agentic search grep` | none | ~40 | 3 | grey literature |
| 2026-12-19 | web search | `LLM code generation confusable APIs similar names wrong API choice benchmark "API confusion" repository internal functions` | extended | ~10 | 1 | |
| 2026-12-19 | web search | `coding agent reads relevant file but does not use information context utilization trajectory "read" "used" analysis 2026` | extended | ~9 | 2 | ContextBench |
| 2026-12-19 | web search | `LLM agent duplicates existing utility function codebase awareness benchmark 2026 arXiv "existing utilities" OR "existing helpers"` | extended | ~10 | 0 | |
| 2026-12-19 | web search (RU) | `ИИ-агент не находит существующую функцию в репозитории пишет заново исследование Claude Code CLAUDE.md эксперимент` | RU | ~17 | 0 | practice posts |
| 2026-12-19 | arXiv API | `abs:"reuse" AND abs:"coding agent"` | sorted by date, 40 | 40 | 0 | |
| 2026-12-19 | arXiv API | `abs:"helper function" AND (abs:agent OR abs:LLM)` | 30 | 4 | 1 | |
| 2026-12-19 | arXiv API | `abs:"existing code" AND abs:"coding agents" AND (abs:duplicat* OR abs:reimplement* OR abs:redundan*)` | 30 | 1 | 0 | |

## R3. Tools

| date | database / site | exact query | filters | found | selected | note |
|---|---|---|---|---|---|---|
| 2026-12-19 | PyPI JSON API | `pycg pyan3 python-scalpel jarviscg cosmic-ray mutmut MutPy hypothesis crosshair-tool pynguin atheris jscpd astroid code2flow pyre-check pytype pyright jedi libcst hypothesmith mutatest poodle` | latest version | 26 | 12 | versions, dates, licences |
| 2026-12-19 | GitHub API | `repositories of the tools above, plus OpenDCAI/RepoReuse, anthropics/claude-code, clonebench/BigCloneBench, CordyJ/Open-NiCad, che-shr-cat/tocs, SWE-bench/SWE-smith` | licence, releases | 20 | 16 | |
| 2026-12-19 | code.claude.com | `cli-reference, headless, tools-reference, memory, env-vars, settings, permission-modes, agent-sdk/typescript, agent-sdk/claude-code-features` | | 9 | 9 | official documentation |
| 2026-12-19 | GitHub | `anthropics/claude-code CHANGELOG.md, searched by flag names` | 0.2.21..2.1.353 | | | |
| 2026-12-19 | Zenodo API | `record 10198952 (GPTCloneBench data)` | | 1 | 1 | licence differs from README |
| 2026-12-19 | web search | `trivial compiler equivalence equivalent mutants Python bytecode mutation testing` | none | 10 | 2 | |
| 2026-12-19 | web search | `procedurally generated synthetic code repositories benchmark coding agents controllable difficulty contamination-free 2026` | extended | 10 | 3 | ToCS |
| 2026-12-19 | web search | `coding agent controlled experiment synthetic repository helper function discoverability naming docstring distance reuse duplication` | extended | 9 | 1 | `reuse-aware-agent` |
| 2026-12-19 | arXiv API | `abs:"code reuse" AND abs:agent; abs:"helper function" AND abs:agent; abs:duplicat* AND abs:"coding agent"; abs:"synthetic repositor*" AND abs:agent; abs:"procedurally generated" AND abs:code AND abs:agent; ti:"call graph" AND abs:Python; abs:"clone detection" AND abs:Python AND abs:semantic` | sorted by date | 11; 1; 0; 0; 31; 4; 8 | 0; 0; 0; 0; 1; 2; 1 | |
| 2026-12-19 | web search | `synthetic Python codebase generator distractor functions evaluate LLM agent code search find function benchmark seed` | none | 10 | 1 | |
| 2026-12-19 | web search | `"Claude Code" experiment CLAUDE.md instruction "search before" existing utilities duplicate functions measured reuse rate` | none | 18 | 0 | |

## Hand search

- Forward citations of all 7 closest works (Semantic Scholar, OpenAlex).
  The only work citing RepoReuse is the survey arXiv:2612.21569.
- 2026-12-20, after the material review: forward citations of Zhu et al.
  (arXiv:2610.38244), which the 7 above did not include. OpenAlex
  (`filter=referenced_works:W7224807724`): 2 works, the survey arXiv:2612.21569
  and Mettu (2026, Zenodo, DOI 10.5281/zenodo.23896685), added as S34.
  Semantic Scholar: 0 citations for Zhu et al. and for RepoReuse. The review
  also repeated 4 arXiv API queries of R1 and R3 and 1 web search: nothing
  else new.
- Reference lists read: RepoReuse (section 2), LibraryDesignBench, Precedent
  or Intent, `reuse-aware-agent`, Khatri (2026), Fan et al. (2026), Xu et al.
  (2020), Juergens et al. (2010). Benchmarks of several turns listed by RepoReuse
  (`CodeFlowBench`, `MaintainCoder`, `SWE-Chain`, `EvoCode-Bench`, `SWE-EVO`, `LoopsBench`)
  were checked by title and abstract only; none varies helper visibility.
- PyCG comparison table (evaluation/comparison/README.md) led to the JARVIS
  repository and its missing licence.
- Deduplication by arXiv identifier across Semantic Scholar, OpenAlex and the
  arXiv API; proceedings records merged with their arXiv versions.
- Excluded as unrelated after reading the abstract: Jinx, Code Currents,
  dfArena, Take It From Here, `SWE-Residual`, `BOBA-Bench`, `MergeReady-Bench`,
  Is Agent Code Less Maintainable, `Multi-step SWE`, RepoClean, `MemDev-Bench`,
  CodeNib, `Metrics-in-the-Loop`, Change2Task, ReCUBE (for this question).
- Not reachable: Google Scholar (captcha), Connected Papers (browser only),
  OpenReview forum pages (403). No retracted works among those found.
