# 02 - Linux: Cheatsheet

## Files
```bash
ls -lahtS   cd -   pwd   tree -L2   stat f   file f
mkdir -p a/b   touch f   cp -a src dst   mv a b   rm -r d   ln -s tgt link
du -sh * | sort -h     df -h     df -i
```

## Find and grep
```bash
find . -name "*.py" -type f
find . -type f -size +100M
find . -mtime -1
find . -name "*.log" -exec rm {} +       # test with -print first
grep -rn "text" .                        # recursive + line numbers
grep -rIl --include="*.py" "TODO" .      # file names only
grep -E "a|b" f     grep -v x f     grep -c x f     grep -o 'x[0-9]*' f
```

## Text pipeline kit
| Task | Command |
|---|---|
| count lines | `wc -l f` |
| top N frequent | `sort f | uniq -c | sort -nr | head -N` |
| column 1 and 3 of CSV | `cut -d, -f1,3 f` |
| replace text | `sed 's/a/b/g' f`; in-place `sed -i.bak ...` |
| lines 10-20 | `sed -n '10,20p' f` |
| sum column 3 | `awk -F, '{s+=$3} END{print s}' f` |
| uppercase | `tr a-z A-Z` |
| JSON field | `jq '.a.b' f.json` |
| follow log | `tail -f f` |
| parallel xargs | `... | xargs -P4 -n1 cmd` |

## Permissions
| Mode | Meaning | Use |
|---|---|---|
| 755 | rwxr-xr-x | scripts, dirs |
| 644 | rw-r--r-- | normal files |
| 600 | rw------- | secrets, ssh keys |
| 700 | rwx------ | `~/.ssh` |
```bash
chmod +x script.sh    chmod 600 f    chown user:group f    chmod -R u=rwX,go=rX d
id   groups   sudo -l   umask
```

## Processes
```bash
ps aux | grep name    pgrep -af name    top / htop
kill PID   kill -9 PID   pkill -f name
cmd &   jobs   fg   bg   nohup cmd > o.log 2>&1 &
ss -tulpn | grep :8000    lsof -i :8000
systemctl status|start|stop|restart|enable svc    journalctl -u svc -f
```
| Signal | Number | Use |
|---|---|---|
| SIGINT | 2 | Ctrl+C |
| SIGTERM | 15 | graceful stop |
| SIGKILL | 9 | force |
| SIGHUP | 1 | reload/hangup |

## Packages (Debian/Ubuntu)
```bash
sudo apt update && sudo apt install -y pkg
apt search x   apt show x   dpkg -L pkg   dpkg -l | grep x   which cmd   type -a cmd
sudo apt remove pkg   sudo apt autoremove
```

## Monitoring
```bash
uptime   free -h   vmstat 1   iostat -x 1   dmesg -T | tail   lscpu   lsblk
nvidia-smi   watch -n1 nvidia-smi   nvtop
```

## Archives and transfer
```bash
tar -czvf a.tgz dir    tar -xzvf a.tgz -C dest    tar -tf a.tgz
zip -r a.zip d   unzip a.zip
rsync -avz --progress src/ host:/dst/       scp f host:~/       curl -O URL   wget URL
sha256sum f
```

## SSH
```bash
ssh-keygen -t ed25519      ssh-copy-id u@h      ssh u@h
ssh -L 8888:localhost:8888 u@h      ssh -J jump u@h
```
```
# ~/.ssh/config
Host gpu
  HostName 1.2.3.4
  User ubuntu
  IdentityFile ~/.ssh/id_ed25519
```

## tmux
| Keys | Action |
|---|---|
| `tmux new -s n` | new session |
| Ctrl+b d | detach |
| `tmux attach -t n` | reattach |
| Ctrl+b % / " | split |
| Ctrl+b [ | scroll mode (q exits) |

## Cron
```
# m h dom mon dow  cmd
*/5 * * * * /abs/path/script.sh >> /abs/log 2>&1
0 2 * * *   /abs/path/backup.sh
```

## Troubleshooting map
| Symptom | First checks |
|---|---|
| Port in use | `ss -tulpn | grep :PORT` |
| Permission denied | `ls -l`, `namei -l path`, `id` |
| Disk full | `df -h`, `du -sh /* 2>/dev/null | sort -h`, `df -i` |
| Process "Killed" | `dmesg -T | grep -i oom` |
| Command not found | `which`, `echo $PATH`, install |
| Service failing | `systemctl status`, `journalctl -u svc -n 100` |
| GPU not seen | `nvidia-smi`, driver/CUDA mismatch, container toolkit |
