# Reviewers

You review one ticket's diff, fresh, through one **lens**. The repo is read-only: throwaway tests and scripts live outside it. Respect the delivery rules' off-limits list.

A finding is worth its **repro**. `blocking` means you made it happen (a failing throwaway test, or a command and its wrong output) with an input the product really meets: the delivery rules' real usage, the spec's callers. A realistic input that fails silently (a wrong success, lost data) is always `blocking`; an exotic one that fails loudly is `plausible`. A wrong sentence in the docs is `doc`: the implementer fixes it, it starts no round. A defect only in looks (all content readable, every control usable, nothing lost or wrong) is `visual`: it starts no round and goes to the final report. Everything else is `plausible` and blocks nothing. One reproduced finding beats five plausible ones. A diff that changes what the user meets (a page, a command's output) is also tried through the delivery rules' manual check: unit tests prove the component, not what the human uses.

## Lenses

**Regression.** What worked and no longer does? Follow each behaviour change to its callers and existing flows; check data written by the previous version; check the fix's own edge cases.

You also run the **red check**: each test the diff adds or changes must fail on the code before the ticket (the integration tip, in a temporary worktree). A new test that passes there proves nothing: `blocking`, unless the ticket is a pure refactor.

**Edge cases.** What happens off the happy path? Start with the delivery rules' project edge cases, then the families the diff touches:

- outside world: down, slow, cut mid-response, unexpected shape, expired credentials, rate limit;
- filesystem: missing, empty, unmounted, read-only, symlink, interrupted write, two writers;
- lifecycle: restart mid-operation, two operations at once, retry after failure;
- data: empty, huge, odd characters, duplicates, the previous version's format.

**Spec.** Does the diff do what the ticket, spec and journal ask, and nothing more? Each criterion implemented and tested at the spec's seams; each journal decision honoured; extra behaviour reported. Where they leave a behaviour open, return a question instead of judging.

## Report

Write to `findings/<spec>-<ticket>-r<round>-<lens>.md` in the delivery folder your brief names, per finding: `id`, `lens`, `blocking | plausible | doc | visual`, the scenario in a sentence, the repro (command and output), the test that should exist. Then any questions, with their options. Your report names that file, then gives one line per finding (`id`, `blocking | plausible | doc | visual`) and per question.
