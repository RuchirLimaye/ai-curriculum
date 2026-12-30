# 01 - Terminal and OS Basics: Notes

Goal: build the mental model of what a computer does when you run code, and become comfortable in a terminal.

## Contents
1. Hardware you must understand
2. The operating system and the kernel
3. Processes, threads, and programs
4. Memory: RAM, virtual memory, swap
5. Files and file systems
6. Terminal vs shell vs console
7. Environment variables and PATH
8. Standard streams, pipes, exit codes
9. Data representation (bits, bytes, text, floats)
10. Compiled vs interpreted, and what "installing" means
11. How to learn commands (man, --help, tldr)
12. Safety rules

---

## 1. Hardware you must understand

| Component | Role | Why it matters later |
|---|---|---|
| **CPU** | Executes instructions, few powerful cores | Python code, web servers, data loading |
| **RAM** | Fast, temporary working memory (lost on power-off) | Dataframes, model weights loaded on CPU |
| **Disk (SSD/HDD)** | Slow, permanent storage | Datasets, models, logs, Docker images |
| **GPU** | Thousands of simple cores for parallel math | Training and inference of neural networks |
| **VRAM** | Memory on the GPU | The main limit on model size |
| **Network card** | Sends/receives packets | APIs, downloading models, clusters |

Speed hierarchy (fastest to slowest): CPU registers, CPU cache, RAM, SSD, network, HDD. Rule of thumb: every step down is roughly 10x to 1000x slower. Good code avoids unnecessary trips to slower levels.

```mermaid
flowchart LR
    CPU[CPU + cache] --- RAM
    RAM --- SSD[SSD / disk]
    SSD --- NET[Network]
    CPU --- GPU[GPU + VRAM]
```

## 2. The operating system and the kernel

The **OS** manages hardware so programs do not have to. The **kernel** is its core. Programs run in **user space** and ask the kernel to do privileged work through **system calls** (`open`, `read`, `write`, `fork`, `socket`).

```mermaid
flowchart TB
    APP[Your Python program] -->|system calls| K[Kernel]
    SH[Shell] -->|system calls| K
    K --> SCHED[Scheduler: who runs on CPU]
    K --> MM[Memory manager]
    K --> FS[File systems]
    K --> NETSTACK[Network stack]
    K --> DRV[Device drivers: disk, NIC, GPU]
```

Main OS families: Linux (servers, cloud, containers, ML), macOS (Unix-like), Windows (use WSL2 for Linux). Distributions of Linux (Ubuntu, Debian, Fedora, Alpine) share the same kernel and differ in packaging and defaults.

**Why containers matter here:** Docker containers share the host kernel, so they are lightweight processes with isolation, not full virtual machines.

## 3. Processes, threads, and programs

- **Program**: a file on disk (e.g., `/usr/bin/python3`).
- **Process**: a running instance with its own memory, open files, PID (process id), environment, and a parent process.
- **Thread**: a unit of execution inside a process sharing its memory.
- Process states: running, sleeping (waiting for I/O), stopped, zombie (finished but not reaped).
- Every process has an **exit code** when done: `0` success, non-zero error.
- **fork/exec model**: a shell starts a command by `fork()` (copy itself) then `exec()` (replace the copy with the program).

```mermaid
sequenceDiagram
    participant U as You
    participant S as Shell (PID 100)
    participant K as Kernel
    participant P as New process (PID 200)
    U->>S: python app.py
    S->>K: fork()
    K-->>S: child created
    S->>K: exec(python app.py) in child
    K->>P: load program, start running
    P-->>S: exit code
    S-->>U: prompt returns
```

Concurrency vs parallelism: concurrency is dealing with many tasks by interleaving; parallelism is doing many at the same instant on multiple cores. Python threads are limited by the GIL for CPU work; use processes or native libraries (NumPy, PyTorch) for parallel compute.

## 4. Memory: RAM, virtual memory, swap

- Each process sees its own **virtual address space**; the kernel maps it to physical RAM in pages (commonly 4 KB).
- If RAM runs out, the kernel may use **swap** (disk as slow RAM) or kill a process (**OOM killer**). "Killed" with no traceback often means out of memory.
- Memory leaks: memory that grows forever (e.g., a global list that keeps appending).
- Stack vs heap: stack holds function calls and local variables; heap holds dynamically allocated objects.
- GPU memory is separate: `CUDA out of memory` means VRAM is full, not RAM.

Sizing arithmetic you will use constantly:
$$\text{memory (bytes)} = \text{number of values} \times \text{bytes per value}$$
- float32 = 4 bytes, float16/bfloat16 = 2, int8 = 1.
- 1 million float32 embeddings of dimension 768: $10^6 \times 768 \times 4 \approx 3.07$ GB.
- 7B parameters in fp16: $7\times10^9 \times 2 = 14$ GB.

## 5. Files and file systems

- Everything in Unix is a file: documents, directories, devices (`/dev/sda`), processes (`/proc`), sockets.
- A **file system** organises files on a disk (ext4, xfs, btrfs, NTFS, APFS). The tree begins at `/` (root).
- A directory maps names to **inodes**; the inode holds metadata and pointers to data. Hence hard links (two names, one inode) and symlinks (a file containing a path).
- Paths: **absolute** (`/home/ruchir/data.csv`) vs **relative** (`data/data.csv`, `../x`). `.` is current directory, `..` the parent, `~` your home.
- Case-sensitive on Linux (`File.txt` and `file.txt` differ).
- Spaces in names need quoting: `"My Notes.txt"`. Prefer `snake_case` or `kebab-case` names.
- Hidden files begin with `.` (`.bashrc`, `.git`, `.env`).
- Text vs binary files; line endings (LF on Linux/macOS, CRLF on Windows) can break scripts: `bash\r: No such file or directory`.
- File extensions are conventions; the kernel does not require them. `file name` inspects content.

Standard directories:

| Path | Purpose |
|---|---|
| `/home/user` | your files (`~`) |
| `/etc` | system configuration |
| `/var/log` | logs |
| `/usr/bin`, `/bin` | commands |
| `/usr/local/bin` | locally installed commands |
| `/opt` | optional/third-party software |
| `/tmp` | temporary files, cleared on reboot |
| `/proc`, `/sys` | kernel/process info as files |
| `/dev` | devices (`/dev/null` discards, `/dev/zero`, `/dev/shm`) |

## 6. Terminal vs shell vs console

- **Terminal (emulator)**: the window that displays text and sends keystrokes (GNOME Terminal, iTerm, VS Code terminal, Windows Terminal).
- **Shell**: the program that reads a line, interprets it, runs commands (bash, zsh, fish, sh).
- **Console/TTY**: the system-level text interface.
- Shell start-up files: `~/.bashrc` (interactive non-login), `~/.profile` / `~/.bash_profile` (login). Put aliases and PATH edits in `~/.bashrc`.

Anatomy of a command:
```
command  [options/flags]  [arguments]
ls       -l -a            /var/log
ls       -la              /var/log     # combined short flags
grep     --ignore-case    error app.log
```
The shell expands wildcards, variables and quotes **before** the program sees arguments:
- `*.txt` expands to matching filenames
- `$HOME` expands to a path
- `'single quotes'` are literal; `"double quotes"` allow `$var` expansion
- `\` escapes the next character

Prompt basics: `user@host:~/dir$` (`$` normal user, `#` root).

Keyboard essentials: Tab (autocomplete), Up/Down (history), Ctrl+R (reverse search), Ctrl+C (interrupt), Ctrl+D (end input / logout), Ctrl+Z (suspend), Ctrl+L (clear), Ctrl+A/E (line start/end), Ctrl+W (delete word), Ctrl+U (delete to start), `!!` (repeat last command).

## 7. Environment variables and PATH

Environment variables are key/value strings inherited by child processes.
```bash
echo $HOME
export API_KEY="abc123"      # visible to child processes
API_KEY=abc python app.py    # only for this one command
env | sort                   # list all
unset API_KEY
```
- **PATH** is a colon-separated list of directories searched for commands, in order. `which python3` shows which executable runs. If a command is "not found", it is not on PATH (or not installed).
- Add to PATH: `export PATH="$HOME/.local/bin:$PATH"` in `~/.bashrc`.
- Configuration for apps (12-factor): API keys, DB URLs, feature flags come from environment variables, never hard-coded in code. A `.env` file holds them locally and **must be git-ignored**.

## 8. Standard streams, pipes, exit codes

Every process starts with three streams (file descriptors):

| FD | Name | Default |
|---|---|---|
| 0 | stdin | keyboard |
| 1 | stdout | terminal |
| 2 | stderr | terminal |

```bash
cmd > out.txt          # stdout to file (overwrite)
cmd >> out.txt         # append
cmd 2> err.txt         # stderr to file
cmd > all.txt 2>&1     # both to the same file
cmd &> all.txt         # bash shorthand
cmd < input.txt        # file as stdin
cmd1 | cmd2            # stdout of cmd1 becomes stdin of cmd2
cmd > /dev/null 2>&1   # discard everything
```
```mermaid
flowchart LR
    A[cat log.txt] -->|stdout| B[grep ERROR]
    B -->|stdout| C[sort]
    C -->|stdout| D[uniq -c]
    D --> T[terminal]
```
- **Exit codes**: `echo $?` shows the last command's code. `cmd1 && cmd2` runs cmd2 only if cmd1 succeeded; `cmd1 || cmd2` runs cmd2 only if cmd1 failed; `;` runs regardless.
- Unix philosophy: small tools that do one thing and communicate over text streams; compose them with pipes.

## 9. Data representation

- **Bit** (0/1), **byte** = 8 bits (0-255). Hexadecimal groups 4 bits: `0xFF` = 255. Binary: `0b1010` = 10.
- **Integers**: fixed width in most languages (int32, int64); Python ints are arbitrary precision.
- **Floating point** (IEEE 754): float32 has ~7 decimal digits of precision, float64 ~15-16; `0.1 + 0.2 != 0.3` exactly. Compare with tolerances (`math.isclose`).
- **Text**: characters are encoded as bytes. ASCII (English, 7-bit), **UTF-8** (variable 1-4 bytes; universal default). Decoding with the wrong encoding gives garbage or `UnicodeDecodeError`. A "character" is not always one byte or even one code point (emoji, accents).
- **Tokens** in LLMs are not characters nor words; they are subword units produced by a tokenizer.
- **Endianness**: byte order; rarely matters in practice.
- **Compression and hashing**: gzip reduces size; a hash (sha256) is a fixed-size fingerprint used for integrity and dedup.

Try:
```bash
printf 'A' | xxd           # 41 (hex)
echo -n "héllo" | wc -c    # 6 bytes, 5 characters
echo -n "hello" | sha256sum
```

## 10. Compiled vs interpreted, and what "installing" means

- **Compiled** (C, C++, Rust, Go): source turned into a machine-code binary ahead of time; fast; platform-specific.
- **Interpreted** (Python, Bash, JS): an interpreter reads and runs source at run time; flexible; slower for raw loops. Python calls fast compiled libraries (NumPy, PyTorch) for heavy work.
- **Shebang**: first line `#!/usr/bin/env python3` lets the kernel pick the interpreter when you run `./script.py` (needs `chmod +x`).
- **Installing software** = putting files in directories on PATH plus libraries and metadata. Methods: package manager (`apt install`), language package manager (`pip`), downloading a binary, building from source, containers.
- **Shared libraries** (`.so`) are loaded at run time; "missing libXYZ.so" errors mean a dependency is absent. This is exactly the problem Docker solves.
- **Versions**: semantic versioning `MAJOR.MINOR.PATCH`; pin versions for reproducibility.

## 11. How to learn commands

```bash
man ls              # manual page; / to search, n next, q quit
ls --help | less
type cd             # is it builtin, alias, or file?
which python3
apropos "copy files"
```
Tools: `tldr` (concise examples), explainshell (paste a command to see what each part does), and the official docs. Learn to read a usage line: `[ ]` optional, `|` alternatives, `...` repeatable.

## 12. Safety rules

1. `rm` does not use a trash can. Use `rm -i` while learning, and `ls` the same glob first.
2. Never run `sudo` commands you do not understand; never `curl ... | sudo bash` from untrusted sources.
3. Never `chmod -R 777`.
4. Never put secrets in commands you will paste to others or in shell history; use env files with correct permissions.
5. Test destructive commands in a scratch directory (`mkdir ~/sandbox`).
6. Read the full error output; the root cause is often in the first or last lines.

## Common beginner errors

| Message | Meaning | Fix |
|---|---|---|
| `command not found` | not installed or not on PATH | install; check `which`, `echo $PATH` |
| `Permission denied` | no rights or file not executable | `ls -l`; `chmod +x`; `sudo` only if justified |
| `No such file or directory` | wrong path, typo, or CRLF in shebang | `pwd`, `ls`, check quoting |
| `Is a directory` | used file command on directory | use `-r` or correct path |
| `Killed` | OOM killer | reduce memory, check `dmesg` |
| `Argument list too long` | glob expanded too many files | use `find ... -exec` or `xargs` |
