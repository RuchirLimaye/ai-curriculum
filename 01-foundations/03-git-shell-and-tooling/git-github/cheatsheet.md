# 04 - Git and GitHub: Cheatsheet

## Setup
```bash
git config --global user.name "Name"        git config --global user.email "me@x.com"
git config --global init.defaultBranch main git config --global pull.rebase true
git config --global alias.lg "log --oneline --graph --decorate --all"
ssh-keygen -t ed25519 -C "me@x.com"         ssh -T git@github.com
```

## Daily cycle
```bash
git status -s            git diff            git diff --staged
git add -p               git add file        git commit -m "feat: x"
git log --oneline --graph --decorate --all
git pull --rebase        git push
```

## Branches
```bash
git switch -c name   git switch name   git switch -   git branch -d name   git branch -vv
git merge name       git merge --no-ff name    git merge --abort
git rebase main      git rebase -i HEAD~N      git rebase --continue|--abort
```

## Remotes
```bash
git clone URL            git remote -v           git remote add origin URL
git fetch --prune        git push -u origin name git push --force-with-lease
git push origin --delete name                    git remote add upstream URL
```

## Undo map
| I want to | Command |
|---|---|
| discard edits in file | `git restore file` |
| unstage | `git restore --staged file` |
| fix last commit | `git commit --amend` (unpushed) |
| undo commit, keep staged | `git reset --soft HEAD~1` |
| undo commit, keep unstaged | `git reset HEAD~1` |
| undo commit and edits | `git reset --hard HEAD~1` |
| undo pushed commit | `git revert SHA` |
| stash / restore work | `git stash push -m msg` / `git stash pop` |
| copy a commit | `git cherry-pick SHA` |
| find lost commit | `git reflog` |
| find bug-introducing commit | `git bisect start; bad; good; run` |
| stop tracking file | `git rm --cached file` |
| preview clean | `git clean -n` |

## Inspect
```bash
git show SHA     git log -p file     git log -S"text"     git log --author=X --since=2.weeks
git blame -L 10,20 file              git shortlog -sn     git diff main...feature
git ls-files     git cat-file -p HEAD     git rev-parse --short HEAD
```

## Revision syntax
| Expr | Meaning |
|---|---|
| `HEAD` | current commit |
| `HEAD~2` | two commits back |
| `HEAD^2` | second parent (merge) |
| `A..B` | commits in B not in A |
| `A...B` | in either but not both |
| `@{1}` | previous position (reflog) |
| `main@{yesterday}` | main as of yesterday |

## Conflict recipe
1. `git status` -> files "both modified"
2. open file, choose final text, delete `<<<<<<<`, `=======`, `>>>>>>>`
3. `git add file`
4. `git commit` (merge) or `git rebase --continue`
5. Abort anytime: `git merge --abort` / `git rebase --abort`

## Conventional Commits
`feat:` `fix:` `docs:` `style:` `refactor:` `perf:` `test:` `build:` `ci:` `chore:` ; breaking: `feat!:`

## .gitignore starter (Python/ML)
```
.venv/  __pycache__/  *.pyc  .env  .ipynb_checkpoints/  .DS_Store
*.pt *.ckpt *.safetensors  data/  models/  .pytest_cache/  dist/  *.egg-info/
```

## GitHub
```bash
gh auth login   gh repo create name --public --source=. --push
gh pr create --fill   gh pr checkout N   gh pr merge --squash   gh issue create
```
PR checklist: small, linked issue, description (what/why/test), CI green, self-reviewed, no secrets, docs updated.

## Safety rules
1. Never rewrite shared history. 2. `--force-with-lease`, never plain `--force`. 3. Commit often locally; push when coherent.
4. Secrets leaked -> rotate first. 5. `git status` before and after every risky command. 6. `reflog` saves you for ~90 days.
