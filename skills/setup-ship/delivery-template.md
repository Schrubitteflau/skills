<!-- setup-ship rules-version: N -->
# Delivery

Read by `/ship` and its subagents.

## Checks

- Verify: `<command>`, the full suite, run by the merger at each merge on the integration branch, never by
  implementers or reviewers.
- Targeted tests: `<command> <test files>`, what implementers and reviewers run on the test files a change touches or
  that cover the changed code.
- Manual check: how an agent tries a change the way its user meets it, in a sandbox: `<sandbox command>`; <how to stop
  it, what it isolates>; <what to look at: a page loaded in headless Playwright with its console errors and the
  expected text, a command run on a fixture, ...>. Headless and quick, read as text.
- Layout check, only when the human asks or a ticket is about layout: <widths, themes, devices to look at>.

## Off-limits

- Real data, never read or written: <paths>.
- Real actions, never performed: <actions>.
- Paid services, never called for real: <service, and what may run instead>.
- Shared resources: <e.g. the human's dev server>.

## Branches and commits

- Running `/ship` is the human's request to commit on its `ship/<n>` branches, never on the default branch.
- Commit messages: <language and style>.
- At the end: <push, PR, who merges>.

## Docs

- ADRs, glossary: <where>. Review standards: <file>.

## Real usage

<Who calls the code and with what: typical inputs, sizes, how many at once.> Reviewers block only on these.

## Project edge cases

<Failure modes this project has already met.>
