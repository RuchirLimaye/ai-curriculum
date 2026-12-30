# 04 - Git and GitHub: Notes

Goal: use Git confidently alone and in a team: record history, branch, merge/rebase, collaborate through GitHub pull requests, recover from mistakes, and keep repos clean and safe (no secrets, no giant files).

## Contents
1. Why version control; mental model
2. Setup
3. The basic cycle: status, add, commit, log, diff
4. Ignoring files, good commits
5. Branches and HEAD
6. Merging and conflicts
7. Rebasing and history rewriting
8. Remotes: clone, fetch, pull, push
9. GitHub: PRs, reviews, forks, issues, Actions
10. Undo and recovery toolbox
11. Collaboration workflows
12. Tags, releases, versioning
13. Git internals (just enough)
14. Large files, notebooks, secrets
15. Hooks and automation
16. Troubleshooting

---

## 1. Why version control; mental model

Version control records snapshots of your project so you can see what changed, why, and by whom; go back; work on experiments in parallel; and collaborate without overwriting each other.

Git is **distributed**: every clone has the full history. GitHub/GitLab/Bitbucket are hosts for a shared remote copy, plus collaboration tools.

```mermaid
flowchart LR
    WD[Working directory<br/>files you edit] -->|git add| ST[Staging area / index<br/>next commit]
    ST -->|git commit| LR[Local repository<br/>history in .git]
    LR -->|git push| RR[Remote origin<br/>GitHub]
    RR -->|git fetch| LR
    LR -->|git merge / rebase| WD
    RR -->|git pull = fetch + integrate| WD
    LR -->|git restore / switch| WD
```

Key ideas:
- A **commit** is an immutable snapshot + metadata (author, date, message, parent pointer(s)), identified by a SHA-1/SHA-256 hash.
- Commits form a **DAG** (directed acyclic graph). A **branch** is just a movable label pointing at a commit; **HEAD** points to the branch (or commit) you are on.
- Three states of a file: *modified* (working dir), *staged* (index), *committed* (repo).

## 2. Setup

```bash
git --version
git config --global user.name  "Your Name"
git config --global user.email "you@example.com"
git config --global init.defaultBranch main
git config --global pull.rebase true          # tidy pulls (team preference)
git config --global core.editor "code --wait"
git config --global alias.lg "log --oneline --graph --decorate --all"
git config --global --list
```
Config levels: `--system`, `--global` (`~/.gitconfig`), local (`.git/config`).

SSH key for GitHub:
```bash
ssh-keygen -t ed25519 -C "you@example.com"
cat ~/.ssh/id_ed25519.pub        # paste in GitHub > Settings > SSH keys
ssh -T git@github.com            # test
```
Enable 2FA on GitHub. Use HTTPS + a credential helper or a fine-grained personal access token if SSH is not possible.

## 3. The basic cycle

```bash
git init                    # new repo (creates .git)
git clone URL [dir]         # copy existing repo
git status                  # what changed (-s short)
git add file                # stage file
git add -p                  # stage hunks interactively (review!)
git add .                   # stage all changes in current dir
git commit -m "feat: add loader"
git commit                  # opens editor for a longer message
git log                     # history
git log --oneline --graph --decorate --all
git log -p file             # history with patches
git log --author="Ada" --since="2 weeks ago" --grep="fix"
git show <commit>           # one commit's details
git diff                    # unstaged changes
git diff --staged           # staged changes
git diff main..feature      # between branches
git blame file              # who changed each line
git rm file ; git mv a b    # remove / rename tracked file
```
Habit: `git status` and `git diff --staged` before every commit.

## 4. Ignoring files, good commits

`.gitignore` (patterns, relative to its folder):
```
__pycache__/
*.pyc
.venv/
.env
*.pt
*.ckpt
data/raw/
.ipynb_checkpoints/
.DS_Store
node_modules/
```
Ignoring does not remove already-tracked files: `git rm --cached file`.

**Commit hygiene**
- One logical change per commit; the project should work at every commit.
- Subject: imperative, <= 50 chars ("Add retry to client"), blank line, body explaining *why*.
- Conventional Commits: `feat:`, `fix:`, `docs:`, `refactor:`, `test:`, `chore:`, `perf:`, `ci:`; `feat!:` or `BREAKING CHANGE:` for breaking changes.
- Do not commit: secrets, large binaries, generated files, virtualenvs, personal config.

## 5. Branches and HEAD

```bash
git branch                         # list local
git branch -a                      # include remote-tracking
git switch -c feature/x            # create and switch (older: git checkout -b)
git switch main
git branch -d feature/x            # delete merged   (-D force)
git branch -m old new              # rename
git switch -                       # previous branch
```
```mermaid
gitGraph
    commit id: "A"
    commit id: "B"
    branch feature/rag
    checkout feature/rag
    commit id: "C"
    commit id: "D"
    checkout main
    commit id: "E"
    merge feature/rag id: "M"
```
Naming: `feature/short-name`, `fix/bug-id`, `chore/...`. Keep branches short-lived.

**Detached HEAD**: checking out a commit directly (`git switch --detach <sha>`) puts HEAD on a commit, not a branch. Commits made there can be lost; create a branch (`git switch -c rescue`) to keep them.

## 6. Merging and conflicts

```bash
git switch main
git merge feature/x          # integrate
git merge --no-ff feature/x  # always create merge commit
git merge --squash feature/x # stage as one change, then commit
git merge --abort            # give up
```
- **Fast-forward**: main has not moved; the pointer just advances (no merge commit).
- **Three-way merge**: combines two histories using their common ancestor; creates a merge commit with two parents.

**Conflicts** occur when both sides changed the same lines (or one deleted what the other changed).
```
<<<<<<< HEAD
greeting=Hi
=======
greeting=Hello, World
>>>>>>> feature/greeting
```
Resolution steps:
1. `git status` shows "both modified".
2. Edit the file to the final intended content; remove markers.
3. `git add file`
4. `git commit` (or `git merge --continue` / `git rebase --continue`).
Tools: VS Code merge editor, `git mergetool`, `git checkout --ours/--theirs file` (careful: in rebase, ours/theirs are swapped). Reduce conflicts: small PRs, pull/rebase often, avoid reformatting whole files, agree on formatters.

## 7. Rebasing and history rewriting

Rebase replays your commits on top of another base to keep a linear history.
```bash
git switch feature/x
git rebase main                 # move feature on top of main
git rebase -i HEAD~4            # interactive: pick, reword, edit, squash, fixup, drop, reorder
git rebase --continue | --abort | --skip
git commit --amend              # change last commit (message or content)
git commit --fixup <sha> ; git rebase -i --autosquash main
```
```mermaid
gitGraph
    commit id: "A"
    commit id: "B"
    branch feature
    checkout feature
    commit id: "C"
    commit id: "D"
    checkout main
    commit id: "E"
    commit id: "F"
```
After `git rebase main` the feature commits become `C'`, `D'` on top of `F` (new hashes).

**Golden rule**: never rewrite (rebase/amend/reset) commits that others have pulled. If you rewrote your own pushed feature branch: `git push --force-with-lease` (safer than `--force`).

Merge vs rebase:
| | Merge | Rebase |
|---|---|---|
| History | preserves true history, merge commits | linear, cleaner |
| Safety | non-destructive | rewrites commits |
| Use | integrating shared branches, PR merges | cleaning your own branch before PR; `pull --rebase` |

GitHub PR merge strategies: **merge commit**, **squash and merge** (one commit per PR; common), **rebase and merge**.

## 8. Remotes: clone, fetch, pull, push

```bash
git remote -v
git remote add origin git@github.com:user/repo.git
git push -u origin main         # first push, set upstream
git push                        # later pushes
git fetch                       # download, do not change your branch
git pull                        # fetch + merge (or rebase with pull.rebase)
git pull --rebase
git branch -vv                  # tracking info
git push origin --delete feature/x
git fetch --prune               # remove stale remote-tracking branches
```
- `origin/main` is a **remote-tracking branch**: your last known state of the remote.
- A push is **rejected (non-fast-forward)** when the remote has commits you lack: `git pull --rebase`, resolve, then push.
- `origin` is only a conventional name; `upstream` is conventionally the original repo when working from a fork.

## 9. GitHub: PRs, reviews, forks, issues, Actions

**Pull request (PR) flow**
```mermaid
flowchart LR
    I[Issue] --> B[Branch from main]
    B --> C[Commits]
    C --> P[Push + open PR]
    P --> CI[CI checks: tests, lint]
    P --> R[Code review]
    CI --> M{Approved + green?}
    R --> M
    M -->|yes| MG[Merge: squash/rebase/merge]
    M -->|changes requested| C
    MG --> D[Delete branch, deploy]
```
Good PRs: small, linked to an issue, description of what/why/how-tested, screenshots if UI, self-review first, respond to feedback, keep CI green. Reviewing: be specific and kind, test locally if needed, distinguish blocking vs nit.

**Forks**: copy of someone else's repo under your account. `git remote add upstream <orig-url>`; `git fetch upstream; git rebase upstream/main`; open PR from your fork.

**Repo hygiene**: `README.md` (what, install, run, test), `LICENSE`, `CONTRIBUTING.md`, `.gitignore`, `CODEOWNERS`, issue/PR templates, branch protection (require PR + checks + review on `main`), Dependabot, secret scanning.

**GitHub Actions** (CI): `.github/workflows/ci.yml`
```yaml
name: ci
on:
  pull_request:
  push:
    branches: [main]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with: { python-version: "3.12" }
      - run: pip install -r requirements.txt pytest
      - run: pytest -q
```
Secrets go in repo Settings > Secrets, never in the file.

**gh CLI**: `gh auth login`, `gh repo create`, `gh pr create`, `gh pr checkout 12`, `gh pr merge`, `gh issue list`.

## 10. Undo and recovery toolbox

| Situation | Command | Notes |
|---|---|---|
| Discard unstaged edits to a file | `git restore file` | irreversible for uncommitted work |
| Unstage | `git restore --staged file` | keeps edits |
| Fix last commit message/content | `git commit --amend` | only if not pushed |
| Undo last commit, keep changes staged | `git reset --soft HEAD~1` | |
| Undo last commit, keep changes unstaged | `git reset HEAD~1` (mixed) | |
| Undo last commit and changes | `git reset --hard HEAD~1` | destructive |
| Undo a **pushed** commit | `git revert <sha>` | creates inverse commit; safe |
| Save work temporarily | `git stash push -m "wip"`; `git stash list`; `git stash pop`/`apply` | `-u` includes untracked |
| Copy one commit | `git cherry-pick <sha>` | |
| Recover "lost" commits | `git reflog` then `git switch -c rescue <sha>` | reflog keeps ~90 days |
| Find the commit that broke something | `git bisect start; git bisect bad; git bisect good <sha>; git bisect run ./test.sh` | |
| Who/when changed this line | `git blame -L 10,20 file`; `git log -S"text"` | |
| Remove a file from tracking only | `git rm --cached file` | |
| Clean untracked files | `git clean -n` (dry run) then `-fd` | |
| Abandon merge/rebase | `git merge --abort` / `git rebase --abort` | |

`reset` modes:
```mermaid
flowchart LR
    S[--soft: move branch only] --> M[--mixed default: also reset index]
    M --> H[--hard: also reset working dir]
```

## 11. Collaboration workflows

| Workflow | How | Fits |
|---|---|---|
| **GitHub Flow** | `main` always deployable; short feature branches; PR; merge; deploy | most teams |
| **Trunk-based** | tiny commits to main/short-lived branches, feature flags | high CI maturity |
| **GitFlow** | `main`, `develop`, `feature/*`, `release/*`, `hotfix/*` | scheduled releases |
| **Fork + PR** | contributors fork | open source |

Team agreements: branch naming, commit convention, merge strategy, review rules, who deploys.

## 12. Tags, releases, versioning

```bash
git tag v1.2.0                  # lightweight
git tag -a v1.2.0 -m "release"  # annotated (preferred)
git push origin v1.2.0 ; git push --tags
git describe --tags
```
Semantic versioning `MAJOR.MINOR.PATCH`: breaking / feature / fix. GitHub Releases attach notes and artefacts to tags; CI often builds Docker images on tag push.

## 13. Git internals (just enough)

`.git/` contains: `objects/` (blobs = file contents, trees = directories, commits, tags; content-addressed by hash), `refs/` (branches, tags), `HEAD`, `config`, `index`.
```bash
git cat-file -p HEAD            # show commit object
git cat-file -p HEAD^{tree}     # show tree
git rev-parse HEAD ; git rev-parse --short HEAD
git ls-files ; git ls-tree -r HEAD
git count-objects -vH ; git gc
```
Because objects are content-addressed and immutable, "rewriting history" actually creates new commits; the old ones remain until garbage-collected (hence reflog recovery).

Refspecs and revision syntax: `HEAD~2` (2 commits back, first parent), `HEAD^2` (second parent of a merge), `main..feature` (commits in feature not in main), `main...feature` (symmetric difference), `@{1}` (reflog), `v1.0^{commit}`.

## 14. Large files, notebooks, secrets

- **Large files**: Git stores every version forever; don't commit datasets/model weights. Use **Git LFS** (`git lfs track "*.pt"`), **DVC** (data version control with remote storage), object storage + manifest, or Hugging Face Hub.
- **Notebooks**: diffs are noisy JSON. Use `nbstripout` (strip outputs on commit), `jupytext` (pair with `.py`), or review in GitHub.
- **Secrets**: never commit them. If one leaks: 1) **rotate/revoke the key immediately** (history stays in clones and forks), 2) remove from the tree (`git rm --cached`, `.gitignore`), 3) optionally rewrite history with `git filter-repo` or BFG and force push, 4) check audit logs. Use `.env` (ignored) + `.env.example` (committed), pre-commit `gitleaks`/`detect-secrets`, GitHub secret scanning/push protection.
- **Line endings**: `.gitattributes` with `* text=auto eol=lf`.
- **Submodules** vs **monorepo**: submodules pin another repo at a commit; use sparingly.
- **Worktrees**: `git worktree add ../hotfix hotfix-branch` check out another branch in a second folder.

## 15. Hooks and automation

`.git/hooks/` scripts run on events (pre-commit, commit-msg, pre-push). Share them with the **pre-commit** framework:
```yaml
# .pre-commit-config.yaml
repos:
  - repo: https://github.com/astral-sh/ruff-pre-commit
    rev: v0.6.9
    hooks: [{id: ruff}, {id: ruff-format}]
  - repo: https://github.com/gitleaks/gitleaks
    rev: v8.18.4
    hooks: [{id: gitleaks}]
```
`pip install pre-commit && pre-commit install`. (Check for current versions of `rev`.) CI should run the same checks, because hooks can be skipped.

## 16. Troubleshooting

| Message / symptom | Meaning / fix |
|---|---|
| `fatal: not a git repository` | run `git init` or `cd` to the repo |
| `Your branch is ahead/behind` | push / pull |
| `rejected ... non-fast-forward` | remote has new commits: `git pull --rebase` then push |
| `CONFLICT (content)` | resolve markers, `git add`, continue |
| `detached HEAD` | `git switch -c name` to keep work, or `git switch main` |
| `Please commit or stash your changes` | commit, or `git stash`, then retry |
| `Permission denied (publickey)` | SSH key not added/loaded: `ssh-add`, add public key on GitHub, `ssh -T git@github.com` |
| Committed to the wrong branch | `git switch right; git cherry-pick <sha>`; on wrong branch `git reset --hard HEAD~1` (if unpushed) |
| Pushed a secret | rotate key first (see section 14) |
| Huge repo/slow | find big objects, move to LFS, `git gc`, shallow clone `--depth 1` |
| Wrong author | `git commit --amend --reset-author`; set config |
