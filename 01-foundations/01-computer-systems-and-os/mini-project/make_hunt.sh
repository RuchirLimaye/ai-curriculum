#!/usr/bin/env bash
# Builds the treasure-hunt directory. Usage: bash make_hunt.sh [name]
set -euo pipefail

root="${1:-hunt}"
if [[ ! "$root" =~ ^[A-Za-z0-9_-]+$ ]]; then
  echo "error: name must contain only letters, digits, _ or -" >&2
  exit 2
fi

rm -rf -- "./$root"
mkdir -p "$root"/{depths,logs,archive}

# Deterministic secret so the hunt is reproducible per name.
code="$(printf 'treasure-%s' "$root" | sha256sum | cut -c1-8)"
code_hash="$(printf '%s' "$code" | sha256sum | cut -d' ' -f1)"

cat > "$root/README.txt" <<'EOF'
Welcome to the Terminal Treasure Hunt.
Rules: use only terminal commands (no file manager).
CLUE 1: This folder contains a hidden file. List everything, including hidden entries.
EOF

cat > "$root/.hidden_note.txt" <<'EOF'
CLUE 2: In the 'depths' folder one file is much larger than the others.
Find it by sorting by size, then read its first line.
EOF

# depths: four files of different sizes; the biggest holds the next clue.
echo "nothing here" > "$root/depths/a.dat"
head -c 300 /dev/zero | tr '\0' 'a' > "$root/depths/b.dat"
{
  echo "CLUE 3: Search the logs folder recursively for the word TREASURE and read the matching line."
  head -c 8000 /dev/zero | tr '\0' 'x'
  echo
} > "$root/depths/c.dat"
head -c 1200 /dev/zero | tr '\0' 'd' > "$root/depths/d.dat"

# logs: 500 lines with one buried line.
{
  for i in $(seq 1 500); do
    if [[ "$i" -eq 317 ]]; then
      echo "2025-01-01 12:05:17 WARN TREASURE_CODE=$code (submit with: bash check.sh <code>)"
    else
      printf '2025-01-01 12:%02d:%02d INFO request ok id=%d\n' $(( i / 60 % 60 )) $(( i % 60 )) "$i"
    fi
  done
} > "$root/logs/app.log"

# archive: a decoy and a symlink to practise ls -l.
echo "TREASURE_CODE=decoy000 (this is a decoy, not the real one)" > "$root/archive/old_notes.txt"
ln -s ../logs/app.log "$root/archive/latest.log"

cat > "$root/check.sh" <<EOF
#!/usr/bin/env bash
# Usage: bash check.sh <code>
given="\${1:-}"
if [[ -z "\$given" ]]; then echo "usage: bash check.sh <code>"; exit 2; fi
hash="\$(printf '%s' "\$given" | sha256sum | cut -d' ' -f1)"
if [[ "\$hash" == "$code_hash" ]]; then
  echo "Correct! You completed the hunt."
else
  echo "Not the right code. Keep searching."
  exit 1
fi
EOF

echo "Hunt created in ./$root. Start with: cd $root && cat README.txt"
