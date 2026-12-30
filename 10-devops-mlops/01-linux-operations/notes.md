# 02 - Linux: Notes

Goal: operate a Linux machine (laptop, server, cloud VM, container) confidently: files, text processing, permissions, processes, packages, monitoring, remote access.

## Contents
1. Distributions and the filesystem hierarchy
2. Files and directories (commands in depth)
3. Searching: find, locate, grep
4. Text processing toolbox
5. Users, groups, permissions
6. Processes, jobs, signals, services
7. Packages and software installation
8. System monitoring and resources
9. Disks, mounts, archives, compression
10. SSH and remote work
11. Scheduling: cron and systemd timers
12. Logs and troubleshooting
13. Linux for AI/GPU work
14. Containers: what Linux gives Docker
15. Security hygiene

---

## 1. Distributions and the filesystem hierarchy

| Family | Examples | Package tool | Notes |
|---|---|---|---|
| Debian | Debian, Ubuntu, Mint | `apt`, `dpkg` | most common for ML and cloud images |
| Red Hat | RHEL, Fedora, Rocky, Alma, Amazon Linux | `dnf`/`yum`, `rpm` | enterprise |
| Arch | Arch, Manjaro | `pacman` | rolling |
| Alpine | Alpine | `apk` | tiny, musl libc; popular for small containers but wheels may not install |
| SUSE | openSUSE | `zypper` | enterprise |

Find your system: `cat /etc/os-release`, `uname -a`, `lsb_release -a`.

Hierarchy (FHS): `/` root, `/bin` `/sbin` essential binaries, `/usr` user programs and libraries, `/etc` config, `/var` variable data (logs, caches, spool), `/home` users, `/root` root's home, `/tmp` temp, `/opt` add-on software, `/mnt` `/media` mounts, `/proc` `/sys` kernel interfaces, `/dev` devices, `/run` runtime state, `/srv` served data.

## 2. Files and directories (in depth)

```bash
pwd; ls; ls -l; ls -la; ls -lh; ls -lt; ls -lS; ls -ld dir; ls -R
tree -L 2 -a                 # install: sudo apt install tree
mkdir -p a/b/c               # parents, no error if exist
touch f                      # create empty / update timestamp
cp f g; cp -r d d2; cp -a d d3   # -a preserve attrs
mv f g                       # rename or move
rm f; rm -r d; rm -rf d      # -f force; no undo
rmdir d                      # only if empty
ln f hard; ln -s target soft # hard link / symlink
readlink -f soft             # resolve
stat f; file f
basename /a/b/c.txt; dirname /a/b/c.txt
realpath ./x
```
Globs: `*` any chars, `?` one char, `[abc]`, `{a,b,c}` brace expansion, `**` (with `shopt -s globstar`).
Name rules: avoid spaces, leading `-` (looks like an option; use `--` to end options: `rm -- -weird`).

Hard vs symbolic links:
```mermaid
flowchart LR
    N1[name: a.txt] --> I[(inode 1234 + data)]
    N2[hard link: b.txt] --> I
    S[symlink: c.txt] -->|path string 'a.txt'| N1
```
Deleting `a.txt` keeps data alive through `b.txt`; the symlink `c.txt` breaks (dangling).

## 3. Searching: find, locate, grep

```bash
find . -name "*.py"                       # by name
find . -iname "*.PNG"                     # case-insens
find . -type f -size +100M                # big files
find . -type d -name __pycache__ -prune -o -type f -print
find . -mtime -1                          # modified in last day
find . -type f -name "*.log" -delete      # careful
find . -type f -name "*.txt" -exec wc -l {} +   # run command
find . -type f -print0 | xargs -0 grep -l "TODO" # safe with spaces
locate name                               # indexed (updatedb)
grep -rn "pattern" .                      # recursive, line numbers
grep -rniI --include="*.py" "def main" .  # case-insens, skip binary
grep -E "err(or)?|fail" f                 # extended regex
grep -v "DEBUG" f                         # invert
grep -c ERROR f; grep -o 'id=[0-9]*' f; grep -A2 -B2 ERROR f
```
`rg` (ripgrep) and `fd` are faster, friendlier alternatives (`sudo apt install ripgrep fd-find`).

Regex essentials: `.` any char, `*` zero or more, `+` one or more, `?` optional, `^` start, `$` end, `[a-z]`, `\d` (PCRE: `grep -P`), groups `( )`, alternation `|`, escapes `\.`.

## 4. Text processing toolbox

| Tool | Use | Example |
|---|---|---|
| `cat`, `tac` | print forward/reverse | `cat a b > c` |
| `head`, `tail` | beginning/end; `tail -f` follows | `tail -n 100 -f app.log` |
| `less` | pager (`/` search, `G` end, `q`) | `less +F log` |
| `wc` | count | `wc -l f` |
| `sort` | order (`-n` numeric, `-r`, `-k2`, `-u`, `-h` human) | `sort -k2 -nr f` |
| `uniq` | collapse adjacent duplicates (`-c` counts) | `sort f | uniq -c | sort -nr` |
| `cut` | columns | `cut -d, -f1,3 f.csv` |
| `tr` | translate/delete chars | `tr a-z A-Z`; `tr -d '\r'` |
| `sed` | stream edit | `sed 's/old/new/g'`, `sed -n '10,20p'`, `sed -i.bak ...` |
| `awk` | field-based programs | `awk -F, '$3>100 {s+=$3} END{print s}' f` |
| `paste`, `join` | merge files by line/key | |
| `tee` | write and pass through | `cmd | tee out.txt` |
| `xargs` | build commands from stdin | `... | xargs -n1 -P4 cmd` |
| `jq` | JSON | `curl -s api | jq '.items[] | .name'` |
| `column -t` | pretty table | |
| `diff`, `cmp`, `comm` | compare | `diff -u a b` |
| `cmp`, `md5sum`, `sha256sum` | integrity | |
| `xxd`, `od`, `hexdump` | bytes | |

Classic pipeline (top 10 IPs):
```bash
awk '{print $1}' access.log | sort | uniq -c | sort -nr | head -10
```
awk model: for each line, fields are `$1 $2 ... $NF`; `BEGIN{}` runs before, `END{}` after; built-ins `NR` (line number), `NF` (field count), `FS` (separator).

## 5. Users, groups, permissions

```bash
whoami; id; groups; who; w; last
sudo cmd                      # run as root (policy in /etc/sudoers; edit with visudo)
su - other                    # switch user
adduser alice; usermod -aG docker alice; passwd alice
```
Permission string `-rwxr-xr--`:
```
- rwx r-x r--
| |   |   └── others
| |   └────── group
| └────────── owner (user)
└──────────── type: - file, d dir, l symlink
```
| Bit | File | Directory |
|---|---|---|
| r (4) | read content | list names |
| w (2) | modify content | create/delete entries |
| x (1) | execute | enter (`cd`) and access entries |

```bash
chmod 755 f        # rwxr-xr-x
chmod 644 f        # rw-r--r--
chmod 600 key      # rw-------  (ssh keys)
chmod u+x,g-w f    # symbolic
chmod -R u=rwX,go=rX dir
chown user:group f; chown -R user dir
umask              # default permission mask (022 -> files 644, dirs 755)
```
Special bits: setuid (4xxx), setgid (2xxx), sticky (1xxx, e.g., `/tmp`). Know they exist; avoid setuid in your own work.
Principle of least privilege: give the minimum access. Never `chmod 777`. Do not run application containers as root.

## 6. Processes, jobs, signals, services

```bash
ps aux; ps -ef; ps -eo pid,ppid,user,%cpu,%mem,etime,cmd --sort=-%mem | head
pgrep -af python; pstree -p
top; htop; (in top: P sort CPU, M sort mem, k kill, q quit)
kill PID; kill -TERM PID; kill -9 PID; pkill -f name; killall name
cmd &                 # background; jobs; fg %1; bg %1; Ctrl+Z to suspend
nohup cmd > out.log 2>&1 &   # survive logout
disown %1
nice -n 10 cmd; renice
lsof -i :8000; ss -tulpn | grep 8000    # who uses port 8000
lsof +D dir; lsof -p PID
```
Signals: `SIGTERM` (15) polite stop, program can clean up; `SIGKILL` (9) immediate and uncatchable (use last); `SIGINT` (2) Ctrl+C; `SIGHUP` (1) hangup/reload; `SIGSTOP/SIGCONT`. Docker/Kubernetes send SIGTERM then SIGKILL after a grace period, so apps must handle SIGTERM.

Daemons/services with **systemd**:
```bash
systemctl status ssh
sudo systemctl start|stop|restart|reload ssh
sudo systemctl enable --now myapp      # start at boot
systemctl list-units --type=service --state=failed
journalctl -u myapp -f                 # follow service logs
journalctl -b -p err                   # errors this boot
```
Minimal unit file `/etc/systemd/system/myapp.service`:
```ini
[Unit]
Description=My app
After=network.target

[Service]
User=app
WorkingDirectory=/opt/myapp
EnvironmentFile=/etc/myapp.env
ExecStart=/opt/myapp/.venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8000
Restart=on-failure

[Install]
WantedBy=multi-user.target
```
then `sudo systemctl daemon-reload && sudo systemctl enable --now myapp`.

**tmux** (sessions that survive disconnects):
```bash
tmux new -s work ; Ctrl+b d (detach) ; tmux ls ; tmux attach -t work
Ctrl+b %  (split vertical)   Ctrl+b "  (split horizontal)   Ctrl+b o (switch)   Ctrl+b [ (scroll)
```

## 7. Packages and software installation

```bash
sudo apt update                 # refresh index
sudo apt install -y pkg
sudo apt remove pkg ; sudo apt purge pkg ; sudo apt autoremove
apt search word ; apt show pkg ; apt list --installed | grep name
dpkg -l | grep name ; dpkg -L pkg    # files installed by pkg
which cmd; ldd $(which cmd)          # shared libs
```
- Repositories listed in `/etc/apt/sources.list*`; third-party repos need signing keys (verify source).
- Language managers: `pip`/`uv` (Python), `npm` (Node), `cargo` (Rust). **Never `sudo pip install`**; use venvs.
- Snap/flatpak: sandboxed packaged apps.
- From source: `./configure && make && sudo make install` (prefer package or binary release).
- Curl-pipe installers (`curl ... | bash`): read the script first.
- PATH precedence: `~/.local/bin` often comes before `/usr/bin`; `type -a python3` lists all.

## 8. System monitoring and resources

```bash
uptime; w                         # load averages (1/5/15 min)
free -h                           # memory: look at "available"
vmstat 1 5; iostat -x 1 (sysstat)
df -h; df -i                      # disk space / inodes
du -sh * | sort -h; du -h --max-depth=1 /var | sort -h
ncdu                              # interactive usage
lsblk; mount | column -t
lscpu; nproc; lspci | grep -i nvidia
dmesg -T | tail                   # kernel messages (OOM, disk errors)
nvidia-smi; watch -n1 nvidia-smi; nvitop
iotop, iftop, nload               # io and network
```
Load average vs cores: load of 8 on 8 cores is fully busy; much higher means queueing. High load with low CPU use suggests I/O wait.

Memory reading: "free" is not the key number; "available" includes reclaimable cache. Linux uses spare RAM for disk cache; that is good.

Troubleshooting method: **USE** (Utilisation, Saturation, Errors) for CPU, memory, disk, network.

## 9. Disks, mounts, archives, compression

```bash
lsblk -f; sudo mount /dev/sdb1 /mnt/data; sudo umount /mnt/data
/etc/fstab                               # persistent mounts
tar -czvf out.tar.gz dir/                # create gzip tar
tar -xzvf out.tar.gz -C /dest            # extract
tar -tf out.tar.gz                       # list
zip -r a.zip dir; unzip a.zip
gzip f; gunzip f.gz; xz; zstd (fast, modern)
rsync -avz --progress src/ user@host:/dst/   # trailing slash matters
rsync -a --delete src/ dst/                  # mirror (dangerous)
scp file user@host:/path
```
`df` full? check big files (`du`), logs, docker (`docker system df`), caches (`~/.cache/pip`, `~/.cache/huggingface`).
Inode exhaustion (`df -i`) can fill a disk with many tiny files.

## 10. SSH and remote work

```bash
ssh-keygen -t ed25519 -C "me@laptop"      # ~/.ssh/id_ed25519(.pub)
ssh-copy-id user@host
ssh user@host
ssh -i key user@host -p 2222
ssh -L 8888:localhost:8888 user@host      # local forward: open localhost:8888
ssh -R 9000:localhost:3000 user@host      # remote forward
ssh -J jump user@internal                 # jump host
```
`~/.ssh/config`:
```
Host gpu
  HostName 203.0.113.10
  User ubuntu
  IdentityFile ~/.ssh/id_ed25519
  ServerAliveInterval 30
```
then `ssh gpu`, `scp f gpu:~/`, VS Code Remote-SSH.
Good practice: key authentication only, disable password login and root login in `/etc/ssh/sshd_config`, `chmod 700 ~/.ssh`, `chmod 600 ~/.ssh/id_*`, use passphrase + `ssh-agent`, keep private keys private, rotate.

```mermaid
sequenceDiagram
    participant C as Client
    participant S as Server
    C->>S: connect, negotiate crypto
    S-->>C: host key (verify fingerprint, known_hosts)
    C->>S: prove identity with private key signature
    S-->>C: authenticated session (encrypted)
```

## 11. Scheduling: cron and systemd timers

```bash
crontab -e ; crontab -l
# m h dom mon dow  command
*/5 * * * *   /home/u/bin/health.sh >> /home/u/health.log 2>&1
0 2 * * *     /home/u/bin/backup.sh
@reboot       /home/u/bin/start.sh
```
Cron has a minimal environment (short PATH): use absolute paths, redirect output, make scripts idempotent, avoid overlapping runs (`flock -n /tmp/job.lock cmd`). Test the expression with crontab.guru.

## 12. Logs and troubleshooting

- Logs: `/var/log/syslog`, `/var/log/auth.log`, `/var/log/kern.log`, app logs, `journalctl`.
- `tail -f`, `grep`, `journalctl -u svc --since "1 hour ago"`.
- Method: reproduce, read the exact error, check logs, check resources, change one thing at a time, undo failed experiments, write down the fix.
- Typical issues: port in use (`ss -tulpn`), permission (`ls -l`, `namei -l path`), disk full (`df -h`), DNS (`dig`), time drift, missing library (`ldd`), wrong Python env (`which python`).

## 13. Linux for AI/GPU work

- **NVIDIA stack**: driver (kernel module, `nvidia-smi` version), CUDA runtime/toolkit (`nvcc --version`), cuDNN, framework wheels bundle CUDA runtime. Driver must support the CUDA version used by your framework build.
- Check: `nvidia-smi`, `python -c "import torch; print(torch.cuda.is_available(), torch.version.cuda)"`.
- Pick devices: `CUDA_VISIBLE_DEVICES=0,1 python train.py`.
- `/dev/shm` (shared memory) too small causes DataLoader/Docker errors (`--shm-size`).
- `ulimit -n` open files, `ulimit -a`.
- Huge model files: `~/.cache/huggingface` can use hundreds of GB; set `HF_HOME` to a big disk.
- `watch -n 1 nvidia-smi`, `nvidia-smi dmon`, `nvtop`.
- Long jobs: tmux or `nohup`, log to a file, checkpoint to disk, use `screen`/tmux over SSH.

## 14. Containers: what Linux gives Docker

```mermaid
flowchart TD
    C[Container = a normal process with limits] --> NS[Namespaces: pid, net, mnt, uts, ipc, user]
    C --> CG[cgroups: CPU / memory / IO limits]
    C --> OFS[OverlayFS layered root file system]
    C --> CAP[Capabilities + seccomp: reduced privileges]
```
Try `unshare --pid --fork --mount-proc bash` (as root) to see a new PID namespace; `ps` shows PID 1 as your shell.

## 15. Security hygiene

- Update regularly (`apt upgrade`), enable unattended security updates on servers.
- Firewall: `ufw allow 22/tcp; ufw enable`; cloud security groups.
- SSH keys only, `fail2ban`, minimal open ports (`ss -tulpn` audit).
- Run services as dedicated non-root users.
- Secrets: file mode 600, never in Git/command history; use env files or a secret manager.
- Verify downloads (checksum/signature); avoid piping unknown scripts to a root shell.
- Back up important data (3-2-1 rule) and test restores.
