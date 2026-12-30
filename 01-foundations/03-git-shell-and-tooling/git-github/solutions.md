# 04 - Git and GitHub: Solutions

## Part A
1. Working directory = files on disk you edit; staging area (index) = snapshot you are preparing for the next commit; repository = the stored history in `.git`.
2. Commit: immutable snapshot with metadata and parent pointer(s). Branch: movable pointer to a commit. HEAD: pointer to the current branch/commit (where you are).
3. `fetch` downloads remote changes into remote-tracking branches without touching your branch; `pull` = fetch + integrate (merge or rebase).
4. Fast-forward when the target branch has no new commits since the feature branched (pointer just moves). Three-way when both branches diverged (creates a merge commit).
5. `--soft` moves the branch pointer only; `--mixed` also resets the index (unstages); `--hard` also resets the working directory (discards edits).
6. `revert` adds a new inverse commit without altering history, so collaborators are unaffected; `reset` rewrites history.
7. Rebase creates new commits with new hashes; others' copies diverge from yours and cause duplicate commits and conflicts.
8. `origin/main` is your local record of the remote's main (remote-tracking branch), updated on fetch; `main` is your local branch.
9. HEAD points to a commit rather than a branch. Keep commits by creating a branch: `git switch -c rescue`.
10. A log of where HEAD/branches have pointed; lets you recover commits after reset/rebase/delete.
11. Merge commit: preserves all commits plus a merge commit; Squash and merge: one commit for the whole PR; Rebase and merge: replays commits linearly without merge commit.
12. Fork = server-side copy in your account (GitHub); clone = local copy of a repo on your machine.
13. 1) Revoke/rotate the secret immediately; 2) remove from the working tree and ignore it; 3) optionally rewrite history (`git filter-repo`/BFG) and force push; 4) audit usage/logs; 5) add secret scanning/pre-commit hooks.
14. Git stores every version forever making the repo huge and slow. Use Git LFS, DVC, object storage with a manifest, or Hugging Face Hub.
15. `HEAD~3`: three commits back along first parents. `HEAD^2`: second parent of a merge commit. `main..feature`: commits reachable from feature but not main.

## Part B (key commands)
```bash
git config --global alias.lg "log --oneline --graph --decorate --all"          # 1
printf '.venv/\n.env\n__pycache__/\n' > .gitignore; git check-ignore -v .env   # 2
git add -p ; git commit -m "feat: part of change"                              # 4
git commit --amend -m "new message"; git add forgot.txt; git commit --amend --no-edit   # 5
git switch -c feature/a; ...; git switch main; git merge --no-ff feature/a    # 6
git switch feature/b; git rebase main                                          # 8
git rebase -i HEAD~3   # change 2nd and 3rd 'pick' to 'squash' or 'fixup'     # 9
git stash push -m wip; git switch other; git switch -; git stash pop           # 10
git reset --hard HEAD~2; git reflog; git reset --hard HEAD@{1}                 # 11
git revert <sha>                                                               # 12
git log -S"TODO-X" --oneline; git blame -L /TODO-X/,+1 file                    # 13
git tag -a v0.1.0 -m "first"; git tag; git show v0.1.0                         # 14
gh repo create demo --public --source=. --push; gh pr create --fill; gh pr merge --squash   # 15
git remote add upstream URL; git fetch upstream; git rebase upstream/main      # 16
pip install pre-commit; pre-commit install                                     # 17
```
Item 7 (conflict): create `a.txt` line `x`; branch `b1` changes it to `y`, main changes to `z`; `git merge b1` -> edit -> `git add a.txt` -> `git commit`.

## Part C
1. Remote has commits you do not have. `git pull --rebase` (resolve conflicts if any), then `git push`.
2. Edit file to final content and remove markers; `git add file`; `git commit` (or `git merge --continue`). Verify with `git status`, `git log --graph`.
3. `git branch feature/x` (new branch at current commit); `git reset --hard origin/main` (or `HEAD~1`) on main; `git switch feature/x`.
4. (a) Remove the print, `git add -u`, `git commit --amend --no-edit`. (b) `git reset --soft HEAD~1`, fix, re-commit.
5. `git switch -c rescue` (creates a branch at the current commit); later merge it.
6. `git reset --soft HEAD~1` (or `--mixed`), unstage/remove the file, add it to `.gitignore`/LFS, recommit. Verify with `git log --stat`. (If already pushed: filter-repo/BFG.)
7. `ssh -T git@github.com`; `ssh-add -l`; check key file permissions (600); confirm the public key is on GitHub; remote URL is SSH (`git remote -v`); correct user.
8. `git config --global pull.rebase true` (or `git pull --rebase`), optionally `rebase.autoStash true`.

## Part D
Run `bash gitlab.sh setup all` and follow `lab/*.TASK.txt`; solutions in `mini-project/SOLUTIONS.md`.

## Part E
Merge result:
```
A - B - D - M   (main)
     \     /
      C --      (f)
```
Rebase result (f rebased on main, then fast-forward):
```
A - B - D - C'  (main, f)
```
Rebase gives a straight line; merge keeps the fork and has a merge commit.

## Part F
1. `git log main..feature`
2. `--force-with-lease`
3. `.git/refs/heads/` (and packed-refs)
4. `git ls-files`
5. `git diff --staged` (and `git status`)
