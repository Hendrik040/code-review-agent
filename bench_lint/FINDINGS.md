# Linter signal, filtered by Jev (offline, BugsInPy 100)

`lint_signal.py` → `lint_signal.json`. For each bug: ruff (F, B, E9, PLE, PLW) and pylint
(errors except import resolution, plus a few likely-bug warnings) on the changed Python
files at the reviewed commit; keep warnings on lines the change added; Jev answers one
yes/no question per warning ("does it point to a likely mistake a reviewer should
check?"). Scored against the maintainer's fix. No reviewer runs; Jev calls only.

| | Warnings | Bugs with a warning | Same function as the fix |
|---|---|---|---|
| Raw (whole changed files) | 4,890 | | |
| On added lines | 158 | 34 | 12 |
| Jev ≥ 0.2 | 87 | 25 | 11 |
| Jev ≥ 0.5 | 24 | 11 | 4 |

No warning landed within 2 lines of a fixed line. "Same function" is coarse; reading
the fixes:

- **PySnooper#3** (Jev 0.97): undefined name `output_path`. This is the bug. Every model
  already found it.
- **keras#3** (Jev 0.82, missed by every model): `zip()` of output tensors and masks
  without `strict=`. The fix makes the mask list match the tensor list when a layer does
  not support masking, so the warning points at the right mismatch, indirectly.
- **thefuck#26** (Jev 0.58, module level so not counted as a function hit): `shells`
  imported but unused; the fix uses `shells.and_` instead of a hardcoded `&&`.
- **keras#28, matplotlib#21**: kept by Jev but unrelated to the fix (unused loop
  variable; `_alias_map` set dynamically).

**Reading.** Linters point at the bug in about 3 of 100 cases, one of them (keras#3) a
bug no model found. Jev is a good filter: 4,890 raw warnings → 158 on added lines → 24 at
≥ 0.5, keeping all three useful hints. As a context section it would be cheap and quiet,
but it will not move bugs found by more than one or two on this benchmark.

## Related: where the missed bugs are (impact-exp, bench_impact/missed/)

For the 47 bugs no model found in any run, the maintainer's fix is in a function the
reviewed diff changed for 43 and in a changed file for the other 4; none is in a file the
diff did not touch, and no ODIS caller or callee covered a fixed function. BugsInPy
picks the reviewed commit by blaming the fixed lines, so the buggy code is in the diff by
construction: this benchmark cannot reward context from outside the diff.
