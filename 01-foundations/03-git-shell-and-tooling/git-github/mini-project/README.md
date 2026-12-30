# MP4 - Git Lab: Practice Scenarios with an Automatic Checker

**Module:** 04 Git and GitHub | **Needs:** `git >= 2.23`, bash

> Status note: this script was syntax-checked, but git was not installed on the machine where these docs were written, so the scenarios were not executed end to end. If a scenario misbehaves, treat it as a bug to fix: reading and debugging the script is itself good practice.

## Goal
Learn Git by fixing realistic problems in disposable repositories: reading history, resolving conflicts, recovering lost commits, bisecting a bug, squashing/rebasing, handling a rejected push, cleaning up a leaked secret, and moving work with stash/cherry-pick. A checker tells you when each scenario is solved.

## Files
| File | Purpose |
|---|---|
| `gitlab.sh` | creates the scenarios (`setup`), verifies solutions (`check`), cleans up (`reset`) |
| `SOLUTIONS.md` | commands for each scenario (look only after trying) |

## Run
```bash
cd mini-project
bash gitlab.sh list
bash gitlab.sh setup conflict       # creates lab/conflict and lab/conflict.TASK.txt
cd lab/conflict                     # solve it
cd ../..
bash gitlab.sh check conflict
bash gitlab.sh setup all            # create everything
bash gitlab.sh check all
bash gitlab.sh reset                # delete lab/
```

## Scenarios
| Name | Skill | Problem |
|---|---|---|
| `basics` | log, blame, diff, branches | answer questions about a history |
| `conflict` | merge conflicts | merge two branches that edit the same line |
| `oops-reset` | reflog | recover commits lost by `reset --hard` |
| `bisect` | bisect | find the commit that broke the test |
| `rebase-squash` | interactive rebase | squash 4 messy commits and rebase on updated main |
| `remote` | push/pull, rebase | rejected push in a two-person setup |
| `secret-leak` | .gitignore, rm --cached | stop tracking a committed secret |
| `stash-cherry` | stash, cherry-pick | apply a hotfix while holding uncommitted work |

## How it works

```mermaid
flowchart TD
    CMD[gitlab.sh command] --> L[list]
    CMD --> S[setup name]
    CMD --> C[check name]
    CMD --> R[reset]
    S --> V{name in SCENARIOS?}
    V -->|no| X[error]
    V -->|yes| F[setup_name builds repo with git commands]
    F --> T[writes TASK file]
    C --> K[check_name runs expect assertions using git plumbing]
    K --> P{FAILS == 0?}
    P -->|yes| SOLVED
    P -->|no| N[print which checks failed]
```

### Building blocks in the script
- `init_repo`: `git init`, then `symbolic-ref HEAD refs/heads/main` to force the branch name regardless of your global default; per-repo `user.name/email` so commits work on a fresh machine.
- `commit_file repo file content message [author]`: writes a file, `git add`, and commits with `-c user.name=...` to simulate several authors without changing config.
- `expect description cmd...`: runs a command quietly and prints PASS/FAIL, accumulating the failure count. Checks use Git plumbing, e.g. `git rev-list --count`, `git rev-list --parents -n1 HEAD` (a merge has 3 words: commit + 2 parents), `git merge-base --is-ancestor`, `git ls-files --error-unmatch`, `git check-ignore`.
- Scenario functions are looked up by name: `setup_${name//-/_}`; a whitelist (`SCENARIOS`) prevents arbitrary names (and path tricks) reaching `rm -rf`.
- `reset` refuses to delete anything not named `lab`.
- The `bisect` scenario stores the expected answer in `.git/lab_expected` so it is not visible via `git status` or in the working tree.
- The `remote` scenario creates a **bare** repository as a stand-in for GitHub and two clones for Alice and Bob: the safest way to learn push/pull conflicts with no network.

### Why these scenarios
```mermaid
mindmap
  root((Git skills))
    Reading
      log blame diff
    Integrating
      merge conflicts
      rebase squash
      pull --rebase
    Recovering
      reflog
      revert reset
      bisect
    Daily
      stash cherry-pick
    Hygiene
      gitignore secrets
```

## Tasks
Core:
1. Solve all eight scenarios; keep a log of the commands you used in `NOTES.md`.
2. For every scenario draw the commit graph before and after (paper is fine).
3. Run `git reflog` in two repos and explain each entry.

Extensions (pick 2):
- Add a ninth scenario `amend-wrong-author` (fix author on the last commit and verify with `git log --format=%an`).
- Add a scenario `fork-pr` using two bare repos (`upstream.git` and a fork) where you must rebase onto upstream before a PR.
- Add a scenario `submodule-or-lfs` (track large files via LFS, if installed).
- Add a `solve` command that applies the reference solution automatically, then run `setup all && solve all && check all` as a regression test of the lab itself.
- Add a scenario with a **revert of a merge commit** (`git revert -m 1`).

## Acceptance checklist
- [ ] `bash gitlab.sh check all` reports every scenario SOLVED
- [ ] You can explain why `reset --hard` loses commits from the branch but `reflog` can still find them
- [ ] You can explain when to use merge, rebase, revert, reset, cherry-pick
- [ ] You pushed one of your own repos to GitHub, opened a PR from a branch and merged it with CI green

## Troubleshooting
| Problem | Fix |
|---|---|
| `git: 'switch' is not a git command` | upgrade git (>= 2.23) or use `git checkout` |
| `check` says no lab | run `setup` first from the same directory (the lab path is relative to where you run the script; set `GITLAB_DIR=/abs/path/lab` to fix it) |
| Editor opens during rebase and hangs | set `GIT_EDITOR=true` for non-interactive, or `git config --global core.editor nano` |
| `fatal: unable to auto-detect email` | repos have local identities; global identity needed only for your own repos |
