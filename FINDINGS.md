# Findings: `helper-reuse`

Short, with numbers; every figure carries a `[C..]` tag and a row in `CLAIMS.md`.
Unconfirmed items are marked `[unconfirmed: reason]`.

Scope: Claude Code headless with `claude-haiku-5-5`, `claude-sonnet-5-5`, `claude-opus-5-5` and
`claude-fable-5-2`, CLI 2.1.353 to 2.1.357, 19 to 23 December 2026, 7 140 sessions [C50][C55].
Tasks are one turn on small synthetic Python repositories, and the task always names the file
to edit. Nothing here is about other agents or about real repositories.

## Answer

- Where the helper sits decides almost everything. In the file the task names, every model
  called it in 99% or more of sessions, whatever its name, docstring or the size of the
  repository [C09][C10]. One module away with no hint, reuse fell by 96 points (interval 93 to
  99) and stayed at 0 for haiku and sonnet [C09][C12].
- Sessions that missed the helper had not found it. In stage A all 463 sessions without reuse
  at the sibling and the deep module never had the helper in a tool output, and only 3 of them
  searched before the first edit; 16 of the 19 sessions that did search reused it [C13]. In
  most tasks the text stated the whole rule, so the agent's own function also passed the hidden
  tests in 467 of 469 stage A sessions without reuse [C57].
- When the task asks for "the format used by the project", the agent looks: haiku and sonnet
  found the helper in the sibling module in 30 of 30 pilot sessions without a hint [C08].
- The best measure is 1 line in `CLAUDE.md`: "Before writing new code, search the repository
  for existing functions that already do what you need, and call them instead of writing your
  own." With it reuse at the sibling module was about 1.0 for all 4 models, 21 points (17 to
  26) above a full signature map, which gave 78% [C34][C36]. Stage B gave 0.99 to
  1.0 with the line in every cell, at the deep module and in the large repository too [C45].
- A signature map in `CLAUDE.md` works for sonnet, opus and fable (95% to 100%) and much less
  for haiku (18%) [C34]. With the map, the deep module and a large repository with decoys add up:
  at the deep module the large repository lowered reuse by 23 points (16 to 30) [C47].
- With the map, the properties of the helper matter a little, only for haiku and sonnet: no
  docstring lowered reuse by 10 points (5 to 15), the large repository with decoys by 6 (3 to
  10) [C37][C39]. An opaque name did not lower reuse by 10 points: +3 (−4 to +9) in the repeat
  [C53]. No decoy was called in stages A and A' [C16][C42].
- Models: with the helper outside the named file and no hint, only opus (3% to 5%) and fable
  (8% to 12%) ever called it [C12]. Over all A' conditions haiku reused in 39% of sessions, the
  others in 81% to 90% [C40].

## What it rests on

- 20 generated task families, each with a helper whose rule has a seeded detail; reuse is
  decided by a mutant of the helper (the hidden tests fail on the mutant only if the agent's
  code calls it), checked on 3 355 planted cases with 0 failures [C01][C04][C06].
- Confirmatory stages A (2 880 sessions) and A' (2 160), exploratory stage B (1 440), and a
  repeat of 4 A' conditions on new seeds a day later on a newer CLI (480), which gave the
  baseline, the deep module and the line within 1 point of A' [C02][C50][C52].
- 95% intervals by bootstrap over the 20 families; criteria fixed in `CRITERIA.md` before the
  first model call; stage A' was added after the first stage A data and before its own.

## What we do not know

- Whether the line works because it asks for a search or because it asks to call what is found:
  the 2 parts were not tested apart.
- Real repositories, where the helper already has call sites, longer tasks and other agents were
  not tested.
- Sessions that read the helper's file before the first edit reused it in 97% to 99.8% of cases
  [C58]; this is an association, and with the named rule reuse was 100% while only 68% read the
  file [C58].
- In A' the deep module (−5 points) and the opaque name become "not enough to say" on the
  sessions of a single CLI version [C38]; the name claim rests on the repeat [C53].
- The parts of the large repository (more files, a longer map, 2 decoys) were not separated.
