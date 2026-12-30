# 01 - Terminal and OS: Solutions

## Part A
1. A program is a file on disk; a process is a running instance with its own PID, memory and open files.
2. Direct hardware access, memory management and scheduling, file system and network access (via system calls); user programs must ask it.
3. The Linux OOM killer ended it because RAM ran out. Check `dmesg | grep -i kill`.
4. Each process sees its own contiguous address space that the kernel maps onto physical RAM pages (and swap).
5. Terminal is the window displaying text and sending keys; shell is the program interpreting the typed commands.
6. 0 = stdin, 1 = stdout, 2 = stderr.
7. Run cmd1; if it succeeds run cmd2; if cmd1 or cmd2 fail run cmd3. Note: cmd3 also runs if cmd2 fails, so it is not a clean if/else.
8. Binary floating point cannot represent 0.1 or 0.2 exactly; the sum differs by a tiny error. Use `math.isclose`.
9. `é` takes 2 bytes in UTF-8, the other four letters 1 byte each.
10. $2\times10^6 \times 384 \times 4 = 3.072\times10^9$ bytes, about 3.07 GB.
11. PATH lists directories searched for commands; `which cmd` shows the path that would run.
12. It contains secrets (API keys, passwords) that would leak in the repo history.
13. Single quotes are literal (`$HOME`), double quotes expand the variable (`/home/user`).
14. It tells the kernel which interpreter should run the script when it is executed directly.
15. The kernel.

## Part B
```bash
mkdir -p ~/sandbox/w01 && cd ~/sandbox/w01
mkdir -p proj/{src,tests,docs,data/raw,data/processed}                 # 1
touch proj/src/{main,utils,config}.py                                  # 2
echo hello > proj/docs/a.txt; echo world >> proj/docs/a.txt; cat proj/docs/a.txt   # 3
cp -r proj/docs proj/docs_backup; mv proj/docs/a.txt proj/data/raw/    # 4
ls -lahS proj                                                          # 5 (use find proj -type f -ls for recursive)
history | tail -n 5                                                    # 6
echo "$PATH" | tr ':' '\n'                                             # 7
ls /nonexistent 2> err.txt                                             # 8
ls /etc /nonexistent &> both.txt                                       # 9  (or > both.txt 2>&1)
ls /nonexistent 2>/dev/null; echo $?                                   # 10 -> 2
MODE=dev bash -c 'echo $MODE'; echo "after: [$MODE]"                   # 11
ls /etc | wc -l                                                        # 12
printf 'Hi' | xxd                                                      # 13 -> 4869
printf 'hello' | sha256sum                                             # 14 -> 2cf24dba...
which python3; python3 --version                                       # 15
```

## Part C
1. Linux is case-sensitive; the command is `ls`.
2. The file lacks execute permission (`chmod +x run.sh`), or the file system is mounted `noexec`, or the shebang interpreter path/CRLF is wrong. Also could be directory permissions.
3. The shell splits it into two arguments. Quote it (`cat "my notes.txt"`) or escape the space (`cat my\ notes.txt`).
4. `echo` prints all args space-separated. Use `printf '%s\n' $HOME/*.txt` or `ls -1 $HOME/*.txt`.
5. Windows CRLF line endings. Fix: `dos2unix run.sh` or `sed -i 's/\r$//' run.sh`; configure the editor to use LF.
6. You end up in the previous directory, which was `data` (`cd -` toggles). Output prints the path.
7. It would try to delete `/` too (with `--no-preserve-root` protections on modern systems, but still catastrophic in other forms). Protect by using `ls` first, `rm -i`, avoiding `-rf` unless sure, and tab completion.

## Part D (sample)
```bash
{
  date
  uname -sr
  echo "CPUs: $(nproc)"
  free -h | awk '/Mem:/ {print "RAM total: "$2}'
  df -h / | awk 'NR==2 {print "Disk free: "$4}'
  du -sh ~/* 2>/dev/null | sort -rh | head -3
  history | awk '{print $2}' | sort | uniq -c | sort -rn | head -5
} > report.txt
```
