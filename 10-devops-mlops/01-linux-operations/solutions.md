# 02 - Linux: Solutions

## Part A
1. `755`: owner rwx, group r-x, others r-x. `640`: owner rw-, group r--, others none.
2. Hard link: another name for the same inode; data persists until all names are removed. Symlink: a path string; if the target is deleted the link dangles (broken).
3. Directory `x` means permission to traverse it (look up names inside); without it you cannot access any entry by name, even with file read permission.
4. SIGTERM first (lets it flush and clean up); SIGKILL only if it ignores SIGTERM or hangs.
5. About 3 runnable tasks per core on average: the machine is oversubscribed, tasks wait in queue.
6. `available`: free plus reclaimable cache. `free` alone is misleading because Linux caches files in spare RAM.
7. `update` refreshes the package index; `upgrade` installs newer versions of installed packages.
8. It modifies system Python packages managed by apt and can break OS tools; use venv/uv/pipx.
9. With trailing slash it copies the *contents* of `src` into `dst`; without, it creates `dst/src`.
10. Cron runs with a minimal environment and PATH, no venv activation, different working directory. Use absolute paths.
11. Namespaces isolate what a process can see (pids, network, mounts); cgroups limit what it can use (CPU, memory). Together plus an image file system they form a container.
12. Shared memory file system used for inter-process communication; PyTorch DataLoader workers use it. Docker defaults to 64 MB, causing "bus error"; fix with `--shm-size` or `--ipc=host`.
13. Forwards local port 8888 through the SSH tunnel to port 8888 on the remote machine (e.g., Jupyter); you browse `localhost:8888`.
14. Gives everyone write and execute; breaks least privilege and may enable tampering/privilege escalation.
15. Inode exhaustion: millions of tiny files used all inodes. Check `df -i`.

## Part B
```bash
mkdir -p ~/sandbox/w02 && cd ~/sandbox/w02
cat > data.csv <<'EOF'
id,name,score
1,ada,91
2,linus,78
3,grace,95
4,alan,88
5,dennis,67
6,ken,72
7,barbara,99
8,guido,84
EOF
tail -n +2 data.csv | cut -d, -f2 | sort                       # 2
awk -F, 'NR>1 {s+=$3; n++} END {print s/n}' data.csv           # 3
tail -n +2 data.csv | sort -t, -k3 -nr | head -3 | cut -d, -f2,3   # 4
touch f{01..20}.txt                                             # 5
for f in f*.txt; do n=${f//[!0-9]/}; (( 10#$n % 2 == 0 )) && rm "$f"; done
printf '#!/usr/bin/env bash\necho hello\n' > hello.sh; chmod +x hello.sh; ./hello.sh; ls -l hello.sh   # 6
touch secret; chmod 600 secret; ls -l secret                    # 7
python3 -m http.server 8123 & sleep 1; ss -tulpn | grep 8123; curl -I localhost:8123; kill %1   # 8
ps -eo pid,comm,%mem --sort=-%mem | head -6                     # 9
sleep 300 & jobs; fg %1   # then Ctrl+C                          # 10
tar -czvf archive.tgz --exclude='*.log' -C ~/sandbox w02; tar -tf archive.tgz | head
mkdir -p /tmp/restore && tar -xzvf archive.tgz -C /tmp/restore  # 11
find ~ -type f -size +1M -mtime -30 2>/dev/null                 # 12
mkdir -p /tmp/keytest && ssh-keygen -t ed25519 -N "" -f /tmp/keytest/id -q && ssh-keygen -lf /tmp/keytest/id.pub && chmod 600 /tmp/keytest/id   # 13
printf '30 7 * * 1-5 cmd\n*/15 * * * * cmd\n' > cron.txt        # 14
ss -ltn | tail -n +2 | wc -l                                    # 15
```

## Part C
1. Missing execute bit (`chmod +x`); or path/dir lacks `x`; or filesystem mounted `noexec`; or CRLF shebang issue (message differs).
2. `chmod 600 ~/.ssh/id_ed25519`.
3. Cron uses system Python without your venv; activate the venv in the command (`/path/.venv/bin/python script.py`) or use absolute interpreter paths.
4. `df -h`; `sudo du -xh / --max-depth=1 | sort -h | tail`; drill into largest; check `/var/log`, docker (`docker system df`), caches, deleted-but-open files (`lsof +L1`); clean safely (journalctl --vacuum-size, docker prune).
5. `ss -tulpn | grep :8000` or `lsof -i :8000`, then stop the process properly or pick another port.
6. Deleting requires write permission on the **directory**, not the file; also check immutable attribute (`lsattr`), read-only mount, sticky bit directories (`/tmp`).
7. NVIDIA Container Toolkit installed and Docker configured, run with `--gpus all`; CUDA image/driver compatibility.

## Part D
```bash
find /var/log -type f -readable -exec du -h {} + 2>/dev/null | sort -rh | head -5
```

## Part E
1. False (it cannot be caught).
2. False (dangling).
3. False (`>` overwrites; `>>` appends).
4. True (SSH refuses keys readable by others).
5. False (least privilege: use sudo only when needed).
