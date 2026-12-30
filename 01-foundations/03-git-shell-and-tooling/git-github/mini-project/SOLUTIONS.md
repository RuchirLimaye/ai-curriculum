# Git Lab Solutions

Attempt each scenario first. Run `bash gitlab.sh check <name>` to verify. Paths are relative to `lab/`.

## basics
```bash
cd lab/basics
git rev-list --count main                      # Q1
git log --format='%an' --diff-filter=A -- config.yaml   # Q2
git log --format='%s' --diff-filter=D -- old.txt         # Q3
git branch | wc -l                             # Q4
printf '%s\n' 6 "Carol White" "remove legacy file" 2 > answers.txt
```
(Expected values: 6 commits, Carol White, "remove legacy file", 2 branches. The checker recomputes the truth from the repo.)

## conflict
```bash
cd lab/conflict
git merge feature/greeting       # CONFLICT in app.txt
printf 'greeting=Hi, World\n' > app.txt
git add app.txt
git commit -m "merge feature/greeting"
```

## oops-reset
```bash
cd lab/oops-reset
git reflog                       # find the sha before reset (e.g. HEAD@{1})
git reset --hard HEAD@{1}        # or the sha shown in reflog
```

## bisect
```bash
cd lab/bisect
git log --oneline | tail -1      # first commit sha
git bisect start
git bisect bad HEAD
git bisect good <first-sha>
git bisect run ./test.sh         # prints "<sha> is the first bad commit"
echo <sha> > answer.txt
git bisect reset
```

## rebase-squash
Option B (no editor needed):
```bash
cd lab/rebase-squash
git reset --soft "$(git merge-base main HEAD)"
git commit -m "feat: add search"
git rebase main
```
Option A: `git rebase -i main`, keep first `pick`, change the others to `squash`/`fixup`, then reword the message to start with `feat:`.

## remote
```bash
cd lab/remote/alice
git push                         # rejected
git pull --rebase
git push
```

## secret-leak
```bash
cd lab/secret-leak
git rm --cached .env
echo ".env" >> .gitignore
echo "API_KEY=changeme" > .env.example
git add .gitignore .env.example
git commit -m "chore: stop tracking .env, add .env.example"
```
Then: rotate the real key (it remains in history). To purge history: `git filter-repo --path .env --invert-paths` and force-push, but treat the key as compromised regardless.

## stash-cherry
```bash
cd lab/stash-cherry
git stash push -m wip
git cherry-pick hotfix
git stash pop
```
