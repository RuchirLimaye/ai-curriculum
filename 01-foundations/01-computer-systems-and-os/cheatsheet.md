# 01 - Terminal and OS: Cheatsheet

## Keyboard
| Keys | Action |
|---|---|
| Tab / Tab Tab | autocomplete / list options |
| Up / Down | history |
| Ctrl+R | reverse search history |
| Ctrl+C | stop running command |
| Ctrl+D | end of input / exit shell |
| Ctrl+Z, then `bg`/`fg` | suspend, resume in background/foreground |
| Ctrl+L | clear screen |
| Ctrl+A / Ctrl+E | start / end of line |
| Alt+B / Alt+F | back / forward one word |
| Ctrl+W / Ctrl+U / Ctrl+K | delete word / to start / to end |
| `!!` | repeat last command (`sudo !!`) |
| `!$` | last argument of previous command |

## Navigation and inspection
```bash
pwd                 # where am I
ls -lah             # list long, all, human sizes
ls -lt | head       # newest first
cd /path ; cd ~ ; cd - ; cd ..
tree -L 2           # directory tree, 2 levels
file x ; stat x     # type / metadata
du -sh *            # sizes
df -h               # disk free
```

## Create, copy, move, delete
```bash
mkdir -p a/b/c      touch f.txt
cp -r src dst       mv old new
rm f.txt            rm -ri dir/      # -i asks
ln -s target link   # symlink
```

## Viewing text
```bash
cat f ; less f ; head -n 20 f ; tail -n 20 f ; tail -f log
wc -l f             # lines
```

## Streams
```bash
cmd > f      cmd >> f      cmd 2> e      cmd > f 2>&1      cmd &> f
cmd < in     a | b         a | tee out.txt | b
cmd > /dev/null 2>&1
echo $?       # last exit code
a && b        a || b        a ; b
```

## Variables
```bash
echo $HOME $USER $PATH $PWD $SHELL
export NAME=value        NAME=value cmd
env | sort               unset NAME
which cmd ; type cmd
```

## Quoting
| Form | Result |
|---|---|
| `'$HOME'` | literal `$HOME` |
| `"$HOME"` | expands |
| `$(date)` | command substitution |
| `\$` | literal `$` |
| `"$var with spaces"` | keep as one argument |

## Getting help
```bash
man cmd      cmd --help      type cmd      apropos keyword
```

## Number and size reference
| Unit | Value |
|---|---|
| 1 byte | 8 bits |
| 1 KiB / MiB / GiB | 1024 / 1024^2 / 1024^3 bytes |
| float32 / float16 / int8 | 4 / 2 / 1 bytes |
| hex digit | 4 bits; `0xFF` = 255 |
| 7B params fp16 | about 14 GB |

## Mini decision table
| I want to... | Use |
|---|---|
| see what is using disk | `du -sh * | sort -h` |
| see what is using memory/CPU | `top` / `htop` |
| find a command's location | `which` |
| repeat with a change | Ctrl+R or `!!` |
| run something that survives logout | `tmux` or `nohup` |
