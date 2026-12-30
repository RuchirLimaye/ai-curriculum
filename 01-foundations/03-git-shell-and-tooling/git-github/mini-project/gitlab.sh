#!/usr/bin/env bash
# Git Lab: creates practice repositories with problems to solve, and checks your solutions.
# Usage: bash gitlab.sh list | setup <name|all> | check <name|all> | reset
set -euo pipefail

LAB_DIR="${GITLAB_DIR:-$PWD/lab}"
AUTHOR_NAME="Lab Author"
AUTHOR_EMAIL="lab@example.com"
SCENARIOS=(basics conflict oops-reset bisect rebase-squash remote secret-leak stash-cherry)

# ---------- helpers ----------
die()  { echo "error: $*" >&2; exit 1; }
say()  { printf '%s\n' "$*"; }

is_scenario() {
  local s
  for s in "${SCENARIOS[@]}"; do [[ "$s" == "$1" ]] && return 0; done
  return 1
}

init_repo() {  # dir [bare]
  local d="$1"
  rm -rf -- "$d"
  mkdir -p "$d"
  if [[ "${2:-}" == "bare" ]]; then
    git init -q --bare "$d"
  else
    git init -q "$d"
    git -C "$d" config user.name "$AUTHOR_NAME"
    git -C "$d" config user.email "$AUTHOR_EMAIL"
  fi
  git -C "$d" symbolic-ref HEAD refs/heads/main
}

# commit_file <repo> <file> <content> <message> [author-name]
commit_file() {
  local repo="$1" file="$2" content="$3" msg="$4" author="${5:-$AUTHOR_NAME}"
  mkdir -p "$(dirname "$repo/$file")"
  printf '%s\n' "$content" > "$repo/$file"
  git -C "$repo" add -- "$file"
  git -C "$repo" -c user.name="$author" -c user.email="${author// /.}@example.com" commit -q -m "$msg"
}

write_task() {  # name, text on stdin
  cat > "$LAB_DIR/$1.TASK.txt"
  echo
  echo "=== TASK for '$1' (repo: $LAB_DIR/$1) ==="
  cat "$LAB_DIR/$1.TASK.txt"
}

FAILS=0
ok()  { echo "  [PASS] $*"; }
bad() { echo "  [FAIL] $*"; FAILS=$((FAILS + 1)); }
expect() {  # description, command...
  local desc="$1"; shift
  if "$@" >/dev/null 2>&1; then ok "$desc"; else bad "$desc"; fi
}

# ---------- scenario: basics ----------
setup_basics() {
  local d="$LAB_DIR/basics"; init_repo "$d"
  commit_file "$d" README.md "# Demo project" "initial commit" "Alice Smith"
  commit_file "$d" old.txt "legacy data" "add legacy file" "Bob Jones"
  commit_file "$d" config.yaml "debug: false" "add config" "Carol White"
  git -C "$d" rm -q old.txt
  git -C "$d" -c user.name="Bob Jones" -c user.email=bob@example.com commit -q -m "remove legacy file"
  commit_file "$d" app.py "print('hello')" "add app" "Alice Smith"
  commit_file "$d" app.py "print('hello, world')" "improve greeting" "Carol White"
  git -C "$d" switch -q -c experiment
  commit_file "$d" exp.txt "idea" "experiment: new idea" "Bob Jones"
  git -C "$d" switch -q main
  write_task basics <<'EOF'
Explore the history using git log / blame / show (do not edit the repo).
Write your answers, one per line, into lab/basics/answers.txt (untracked):
  1. How many commits are reachable from main?
  2. Who (author name) added config.yaml?
  3. What is the commit message that deleted old.txt?
  4. How many branches exist?
Hints: git log --oneline, git log --format='%an %s' -- <file>, git log --diff-filter=D, git branch
EOF
}
check_basics() {
  local d="$LAB_DIR/basics" a="$LAB_DIR/basics/answers.txt"
  [[ -f "$a" ]] || { bad "answers.txt missing"; return; }
  local exp1 exp2 exp3 exp4
  exp1="$(git -C "$d" rev-list --count main)"
  exp2="$(git -C "$d" log --format=%an --diff-filter=A -- config.yaml)"
  exp3="$(git -C "$d" log --format=%s --diff-filter=D -- old.txt)"
  exp4="$(git -C "$d" branch --format='%(refname)' | wc -l | tr -d ' ')"
  [[ "$(sed -n 1p "$a" | tr -d ' ')" == "$exp1" ]] && ok "Q1 commit count" || bad "Q1 (hint: git rev-list --count main)"
  [[ "$(sed -n 2p "$a" | sed 's/^ *//;s/ *$//')" == "$exp2" ]] && ok "Q2 author" || bad "Q2 author of config.yaml"
  [[ "$(sed -n 3p "$a" | sed 's/^ *//;s/ *$//')" == "$exp3" ]] && ok "Q3 message" || bad "Q3 deletion message"
  [[ "$(sed -n 4p "$a" | tr -d ' ')" == "$exp4" ]] && ok "Q4 branch count" || bad "Q4 branch count"
}

# ---------- scenario: conflict ----------
setup_conflict() {
  local d="$LAB_DIR/conflict"; init_repo "$d"
  commit_file "$d" app.txt "greeting=Hello" "initial"
  git -C "$d" switch -q -c feature/greeting
  commit_file "$d" app.txt "greeting=Hello, World" "feature: friendlier greeting"
  git -C "$d" switch -q main
  commit_file "$d" app.txt "greeting=Hi" "main: shorter greeting"
  write_task conflict <<'EOF'
You are on main. Merge branch feature/greeting into main.
Git will report a conflict in app.txt. Resolve it so that app.txt contains exactly:
  greeting=Hi, World
Finish the merge with a merge commit (git add, git commit).
EOF
}
check_conflict() {
  local d="$LAB_DIR/conflict"
  expect "on branch main" test "$(git -C "$d" branch --show-current)" == main
  expect "no unmerged files" test -z "$(git -C "$d" diff --name-only --diff-filter=U)"
  expect "no conflict markers" bash -c "! grep -qE '^(<<<<<<<|=======|>>>>>>>)' '$d/app.txt'"
  expect "merge commit exists (2 parents)" test "$(git -C "$d" rev-list --parents -n1 HEAD | wc -w)" -eq 3
  expect "app.txt content is greeting=Hi, World" test "$(cat "$d/app.txt")" == "greeting=Hi, World"
  expect "working tree clean" test -z "$(git -C "$d" status --porcelain)"
}

# ---------- scenario: oops-reset ----------
setup_oops_reset() {
  local d="$LAB_DIR/oops-reset"; init_repo "$d"
  commit_file "$d" README.md "project" "initial commit"
  commit_file "$d" parser.py "def parse(): pass" "important work: add parser"
  commit_file "$d" test_parser.py "def test(): pass" "important work: add tests"
  git -C "$d" reset -q --hard HEAD~2
  write_task oops-reset <<'EOF'
Disaster: you ran 'git reset --hard HEAD~2' and lost two commits.
Recover them so that main again contains the commits
  "important work: add parser" and "important work: add tests"
and parser.py and test_parser.py exist again.
Hints: git reflog ; git reset --hard <sha> (or git switch -c rescue <sha> then merge/reset)
EOF
}
check_oops_reset() {
  local d="$LAB_DIR/oops-reset"
  expect "main has 3 commits" test "$(git -C "$d" rev-list --count main)" -eq 3
  expect "parser commit present" bash -c "git -C '$d' log main --format=%s | grep -qx 'important work: add parser'"
  expect "tests commit present" bash -c "git -C '$d' log main --format=%s | grep -qx 'important work: add tests'"
  expect "parser.py exists" test -f "$d/parser.py"
  expect "test_parser.py exists" test -f "$d/test_parser.py"
}

# ---------- scenario: bisect ----------
setup_bisect() {
  local d="$LAB_DIR/bisect"; init_repo "$d"
  printf '#!/usr/bin/env bash\n# exit 0 = good, non-zero = bad\n! grep -q BUG value.txt\n' > "$d/test.sh"
  chmod +x "$d/test.sh"
  echo "line 0" > "$d/value.txt"
  git -C "$d" add -A
  git -C "$d" commit -q -m "initial: add value.txt and test.sh"
  local i bad_sha=""
  for i in $(seq 1 14); do
    if [[ "$i" -eq 8 ]]; then
      echo "BUG introduced here" >> "$d/value.txt"
      git -C "$d" add -A && git -C "$d" commit -q -m "refactor value handling"
      bad_sha="$(git -C "$d" rev-parse HEAD)"
    else
      echo "line $i" >> "$d/value.txt"
      git -C "$d" add -A && git -C "$d" commit -q -m "update $i"
    fi
  done
  echo "$bad_sha" > "$d/.git/lab_expected"
  write_task bisect <<'EOF'
Some commit in main broke the test (./test.sh fails on HEAD).
Find the FIRST bad commit using git bisect, ideally automated:
  git bisect start ; git bisect bad HEAD ; git bisect good <first-commit>
  git bisect run ./test.sh
Write the commit hash (full or abbreviated) into lab/bisect/answer.txt, then run: git bisect reset
EOF
}
check_bisect() {
  local d="$LAB_DIR/bisect" a="$LAB_DIR/bisect/answer.txt"
  [[ -f "$a" ]] || { bad "answer.txt missing"; return; }
  local given exp
  given="$(git -C "$d" rev-parse --verify -q "$(tr -d ' \n' < "$a")^{commit}" || true)"
  exp="$(cat "$d/.git/lab_expected")"
  [[ -n "$given" && "$given" == "$exp" ]] && ok "found the first bad commit" || bad "not the first bad commit yet"
  expect "bisect session reset (on main)" test "$(git -C "$d" branch --show-current)" == main
}

# ---------- scenario: rebase-squash ----------
setup_rebase_squash() {
  local d="$LAB_DIR/rebase-squash"; init_repo "$d"
  commit_file "$d" README.md "# Project" "initial commit"
  git -C "$d" switch -q -c feature/search
  local i msgs=("wip" "wip 2" "fix typo" "finally works")
  for i in 1 2 3 4; do
    printf 'line %s\n' "$i" >> "$d/search.py"
    git -C "$d" add -A
    git -C "$d" commit -q -m "${msgs[$((i - 1))]}"
  done
  git -C "$d" switch -q main
  commit_file "$d" README.md "# Project (updated docs)" "docs: update readme"
  git -C "$d" switch -q feature/search
  write_task rebase-squash <<'EOF'
Branch feature/search has 4 messy commits and main has moved on.
Goal: feature/search must contain exactly ONE commit on top of the current main,
with a message starting with "feat:" (e.g. "feat: add search"), and a linear history.
Options:
  A) git rebase -i main      (mark commits 2-4 as 'squash' or 'fixup', then reword)
  B) git reset --soft $(git merge-base main HEAD) ; git commit -m "feat: add search" ; git rebase main
Do NOT change main.
EOF
}
check_rebase_squash() {
  local d="$LAB_DIR/rebase-squash"
  expect "main untouched (2 commits)" test "$(git -C "$d" rev-list --count main)" -eq 2
  expect "feature is based on current main" git -C "$d" merge-base --is-ancestor main feature/search
  expect "exactly one commit ahead of main" test "$(git -C "$d" rev-list --count main..feature/search)" -eq 1
  expect "message starts with feat:" bash -c "git -C '$d' log -1 --format=%s feature/search | grep -q '^feat:'"
  expect "search.py has all 4 lines" test "$(git -C "$d" show feature/search:search.py | wc -l | tr -d ' ')" -eq 4
  expect "history linear (no merges)" test "$(git -C "$d" rev-list --merges --count feature/search)" -eq 0
}

# ---------- scenario: remote ----------
setup_remote() {
  local o="$LAB_DIR/remote/origin.git" a="$LAB_DIR/remote/alice" b="$LAB_DIR/remote/bob"
  rm -rf -- "$LAB_DIR/remote"; mkdir -p "$LAB_DIR/remote"
  init_repo "$o" bare
  git clone -q "$o" "$a" 2>/dev/null
  git -C "$a" config user.name "Alice"; git -C "$a" config user.email alice@example.com
  git -C "$a" symbolic-ref HEAD refs/heads/main
  commit_file "$a" README.md "# Team repo" "initial commit"
  git -C "$a" push -q -u origin main
  git clone -q "$o" "$b" 2>/dev/null
  git -C "$b" config user.name "Bob"; git -C "$b" config user.email bob@example.com
  commit_file "$b" b.txt "bob was here" "bob: add b.txt"
  git -C "$b" push -q origin main
  commit_file "$a" a.txt "alice was here" "alice: add a.txt"
  write_task remote <<'EOF'
Two clones of the same origin: lab/remote/alice and lab/remote/bob (origin is lab/remote/origin.git).
Bob already pushed. Alice has a local commit that is NOT pushed.
In lab/remote/alice: try 'git push' (it is rejected: non-fast-forward), then integrate Bob's work
with a REBASE (git pull --rebase) and push, so origin/main has 3 commits and no merge commit.
EOF
}
check_remote() {
  local o="$LAB_DIR/remote/origin.git"
  expect "origin main has 3 commits" test "$(git -C "$o" rev-list --count main)" -eq 3
  expect "origin has alice's commit" bash -c "git -C '$o' log main --format=%s | grep -qx 'alice: add a.txt'"
  expect "origin has bob's commit" bash -c "git -C '$o' log main --format=%s | grep -qx 'bob: add b.txt'"
  expect "history is linear (no merge commits)" test "$(git -C "$o" rev-list --merges --count main)" -eq 0
}

# ---------- scenario: secret-leak ----------
setup_secret_leak() {
  local d="$LAB_DIR/secret-leak"; init_repo "$d"
  commit_file "$d" app.py "import os; print(os.environ.get('API_KEY'))" "add app"
  commit_file "$d" .env "API_KEY=sk-test-12345" "add env file (oops)"
  write_task secret-leak <<'EOF'
The file .env with a secret was committed by mistake.
1. Stop tracking .env but KEEP the file on disk (git rm --cached .env).
2. Add .env to .gitignore.
3. Add a committed .env.example containing API_KEY=changeme
4. Commit everything with a clear message. Working tree must be clean.
Then think: the key still exists in history. What must you do about the key itself? (Answer: rotate it;
history rewriting with git filter-repo is a second step, not a substitute.)
EOF
}
check_secret_leak() {
  local d="$LAB_DIR/secret-leak"
  expect ".env no longer tracked" bash -c "! git -C '$d' ls-files --error-unmatch .env"
  expect ".env still on disk" test -f "$d/.env"
  expect ".env is ignored" git -C "$d" check-ignore -q .env
  expect ".env.example tracked" git -C "$d" ls-files --error-unmatch .env.example
  expect ".env.example has placeholder" grep -q 'API_KEY=changeme' "$d/.env.example"
  expect "working tree clean" test -z "$(git -C "$d" status --porcelain)"
}

# ---------- scenario: stash-cherry ----------
setup_stash_cherry() {
  local d="$LAB_DIR/stash-cherry"; init_repo "$d"
  printf 'title=v1\nbody=text\n' > "$d/app.txt"
  git -C "$d" add -A && git -C "$d" commit -q -m "initial"
  git -C "$d" switch -q -c hotfix
  printf 'title=v1\nbody=text\nhotfix=applied\n' > "$d/app.txt"
  git -C "$d" add -A && git -C "$d" commit -q -m "fix: critical bug"
  git -C "$d" switch -q main
  printf 'title=v1 (wip)\nbody=text\n' > "$d/app.txt"
  write_task stash-cherry <<'EOF'
You are on main with UNCOMMITTED work in app.txt (title=v1 (wip)).
Production needs the commit "fix: critical bug" from branch hotfix on main NOW.
1. A plain cherry-pick will refuse because of your local changes. Use git stash first.
2. git cherry-pick hotfix
3. git stash pop
Result: main has the cherry-picked fix commit, app.txt contains BOTH 'hotfix=applied' and 'title=v1 (wip)',
the stash list is empty, no conflict markers remain. Leave the WIP uncommitted.
EOF
}
check_stash_cherry() {
  local d="$LAB_DIR/stash-cherry"
  expect "fix commit on main" bash -c "git -C '$d' log main --format=%s | grep -qx 'fix: critical bug'"
  expect "stash list empty" test -z "$(git -C "$d" stash list)"
  expect "wip change preserved" grep -q 'title=v1 (wip)' "$d/app.txt"
  expect "hotfix present in file" grep -q 'hotfix=applied' "$d/app.txt"
  expect "no conflict markers" bash -c "! grep -qE '^(<<<<<<<|=======|>>>>>>>)' '$d/app.txt'"
  expect "wip still uncommitted" test -n "$(git -C "$d" status --porcelain)"
}

# ---------- dispatch ----------
fn_name() { echo "${1//-/_}"; }

do_setup() {
  local s="$1"
  is_scenario "$s" || die "unknown scenario: $s (try: list)"
  mkdir -p "$LAB_DIR"
  "setup_$(fn_name "$s")"
}

do_check() {
  local s="$1"
  is_scenario "$s" || die "unknown scenario: $s"
  [[ -d "$LAB_DIR" ]] || die "no lab yet; run: setup $s"
  echo "Checking '$s'"
  FAILS=0
  "check_$(fn_name "$s")"
  if [[ "$FAILS" -eq 0 ]]; then echo "  => '$s' SOLVED"; else echo "  => '$s' not solved yet ($FAILS failing)"; return 1; fi
}

usage() {
  cat <<EOF
Usage: bash gitlab.sh <command>
  list              show scenarios
  setup <name|all>  (re)create a scenario and print the task
  check <name|all>  verify your solution
  reset             delete the whole lab directory ($LAB_DIR)
Requires git >= 2.23 (for 'git switch').
EOF
}

command -v git >/dev/null 2>&1 || die "git is not installed (sudo apt install git)"

cmd="${1:-}"
case "$cmd" in
  list)  printf '%s\n' "${SCENARIOS[@]}" ;;
  setup)
    target="${2:?scenario name or all}"
    if [[ "$target" == "all" ]]; then for s in "${SCENARIOS[@]}"; do do_setup "$s"; done; else do_setup "$target"; fi ;;
  check)
    target="${2:?scenario name or all}"
    rc=0
    if [[ "$target" == "all" ]]; then for s in "${SCENARIOS[@]}"; do do_check "$s" || rc=1; done; else do_check "$target" || rc=1; fi
    exit "$rc" ;;
  reset)
    [[ -n "$LAB_DIR" && "$LAB_DIR" != "/" && "$(basename "$LAB_DIR")" == "lab" ]] || die "refusing to delete '$LAB_DIR' (must be a directory named lab)"
    rm -rf -- "$LAB_DIR"; echo "removed $LAB_DIR" ;;
  *) usage; exit 2 ;;
esac
