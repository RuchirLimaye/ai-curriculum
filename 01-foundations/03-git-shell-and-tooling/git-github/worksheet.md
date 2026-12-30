# 04 - Git and GitHub: Worksheet

Practise in a throwaway repo: `mkdir ~/sandbox/w04 && cd ~/sandbox/w04 && git init`.

## Part A: Concepts
1. Explain working directory, staging area, repository.
2. What is a commit? What is a branch? What is HEAD?
3. Difference between `git fetch` and `git pull`.
4. Fast-forward merge vs three-way merge: when does each occur?
5. What does `git reset --soft`, `--mixed`, `--hard` change?
6. Why is `git revert` safer than `git reset` for pushed commits?
7. Why must you not rebase commits that others already pulled?
8. What is `origin/main` and how is it different from `main`?
9. What does "detached HEAD" mean and how do you keep commits made in it?
10. What is `git reflog` and why does it matter?
11. Explain the three GitHub PR merge strategies.
12. What is the difference between a fork and a clone?
13. A secret was pushed to a public repo. List the correct steps in order.
14. Why shouldn't datasets and model weights be committed to regular Git? Name two alternatives.
15. What do `HEAD~3`, `HEAD^2`, and `main..feature` mean?

## Part B: Hands-on tasks
1. Configure name/email and an alias `lg`. Create a repo, add `README.md`, commit.
2. Create `.gitignore` for Python; verify `.venv/` and `.env` are ignored (`git check-ignore -v .env`).
3. Make 5 commits with Conventional Commit messages; show the graph with `lg`.
4. Change a line, stage only part of a file with `git add -p`, commit; the rest stays unstaged.
5. Amend the last commit message. Then add a forgotten file to it.
6. Create `feature/a`, add 2 commits. Merge into main with `--no-ff`. Show the graph.
7. Create a conflict deliberately between two branches and resolve it.
8. Rebase `feature/b` (created before main moved) onto main and compare the graph with a merge.
9. Interactive rebase: squash 3 "wip" commits into one.
10. Use `git stash` to switch branches with uncommitted changes, then `stash pop`.
11. `git reset --hard HEAD~2` then recover with `reflog`.
12. Revert a middle commit; explain the new history.
13. Find which commit introduced the text "TODO-X" using `git log -S`; use `git blame` on that line.
14. Tag `v0.1.0` (annotated), list tags, show the tag.
15. Create a GitHub repo, push with an SSH key, open a PR from a branch, and merge with squash (use the UI or `gh`).
16. Fork any public practice repo, add `upstream`, fetch, and rebase your branch on it.
17. Add pre-commit with a trailing-whitespace hook; try a failing commit.
18. Add a GitHub Actions workflow that runs `echo ok` on PR; view the run.

## Part C: Debug
1. `git push` says `rejected (non-fast-forward)`. Why and what do you do?
2. After `git merge` you see `<<<<<<< HEAD` in a file. What is the exact sequence to finish?
3. You committed on `main` but wanted a feature branch (not pushed). How to move the commit?
4. You ran `git commit -am` and included a debug print. It is the last commit, unpushed. Fix it in two ways.
5. `git status` says "HEAD detached at 3f2a1b". You made two commits there. Save them.
6. You accidentally committed a 400 MB file one commit ago (not pushed). Remove it from history.
7. `Permission denied (publickey)` when pushing. Give a debugging checklist.
8. `git pull` creates ugly merge commits every time. How do you configure a cleaner flow?

## Part D: Git Lab
Run the scenarios in `mini-project/` (`bash gitlab.sh setup all`) and solve them all with `check`.

## Part E: Draw
Draw the commit graph (boxes and arrows) after each step:
```
git init; commit A; commit B; switch -c f; commit C; switch main; commit D; merge f
```
then redo with `rebase f onto main` instead of merge and compare.

## Part F: Quick quiz
1. Which command shows commits in `feature` not in `main`?
2. Which flag makes force-push safer?
3. Where are branches stored?
4. How do you list files tracked by Git?
5. What command shows what you are about to commit?
