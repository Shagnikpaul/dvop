# Linux Fundamentals Roadmap — Detailed Edition
**For DevOps and Cloud Engineering roles**

> **Status: Batch 1 of 4: Sections 1–4.** Sections 5–16 will follow after style confirmation.

## How to use this file

Each checklist item has:

- **Why it exists:** the reason this thing is there, so it sticks instead of being memorised.
- **Know at minimum:** the practical things to be able to do or explain to get started in a DevOps/cloud role. Go deeper later, when a task needs it.
- **📝 Theory to note:** concepts to write in your own notes (useful for interviews and for understanding). Only the topic names are listed. Study them yourself.

Each section ends with **🔍 Where to read / search**: man pages, official docs and search keywords.

**Safety:** practise on your Fedora machine for harmless commands. Use a disposable VM for anything involving users, permissions on system paths, partitions, formatting or firewalls. Be careful with `rm -rf`, `chmod -R` and `chown -R`.

---

## 1. LINUX FOUNDATIONS

- [ ] **Linux kernel vs distribution vs GNU utilities**
  - **Why it exists:** "Linux" strictly means only the kernel. The kernel alone is not usable. You need a shell, core tools (`ls`, `cp`, `grep`), libraries, an init system and a package manager. A *distribution* bundles all of this.
  - **Know at minimum:**
    - What the kernel does: manages CPU scheduling, memory, devices, filesystems and networking.
    - What GNU userland provides: `coreutils`, `bash`, `glibc`.
    - What a distro adds: package manager, default config, release policy, security patching.
    - Commands: `uname -r` (kernel version), `cat /etc/os-release` (distro info), `hostnamectl`.
  - 📝 **Theory to note:** monolithic kernel vs microkernel (Linux is monolithic with loadable modules); why it's called GNU/Linux; what a distro bundles; LTS vs rolling vs fixed-release distros.

- [ ] **User space vs kernel space**
  - **Why it exists:** to protect the system. Normal programs must not directly touch hardware or other programs' memory, so only the kernel runs in a privileged mode.
  - **Know at minimum:**
    - Programs ask the kernel for services through **system calls** (open, read, write, fork, execve).
    - A crash in user space kills one program; a crash in kernel space can take down the whole system.
    - Try `strace -c ls` or `strace ls` once to *see* syscalls happen.
  - 📝 **Theory to note:** privilege rings (ring 0 vs ring 3); system calls; context switch; the libc wrapper role; kernel modules (preview for Section 15).

- [ ] **Terminal vs shell vs command line**
  - **Why it exists:** three layers that are often confused. Knowing the difference helps in debugging and interviews.
  - **Know at minimum:**
    - **Terminal (emulator):** the window that displays text (GNOME Terminal, tmux, etc.).
    - **Shell:** the program that interprets your commands (bash, zsh, sh).
    - **Command line:** the text interface or prompt you type into.
    - Commands: `echo $SHELL`, `cat /etc/shells`, `ps -p $$`, `tty`.
    - Interactive vs non-interactive shell; login vs non-login shell (matters for which config files load).
  - 📝 **Theory to note:** TTY and pseudo-terminals (pts); sh vs bash vs zsh; POSIX shell.

- [ ] **Bash basics and shell configuration**
  - **Why it exists:** bash is the default shell on most servers. Your customisations (aliases, PATH, prompt) live in config files that load at startup.
  - **Know at minimum:**
    - Config files: `~/.bashrc`, `~/.bash_profile` (or `~/.profile`), `/etc/profile`, `/etc/bashrc` (Fedora/RHEL) or `/etc/bash.bashrc` (Debian/Ubuntu).
    - `source ~/.bashrc` to reload without restarting.
    - Aliases (`alias ll='ls -lah'`), tab completion, command history.
    - Shortcuts: `Ctrl+C`, `Ctrl+D`, `Ctrl+L`, `Ctrl+R` (reverse search), `Ctrl+A/E`.
    - Globbing/wildcards: `*`, `?`, `[a-z]`, and brace expansion `{a,b}`.
    - Quoting basics: single `'` vs double `"` quotes.
  - 📝 **Theory to note:** shell startup file order (login vs non-login); expansion order in bash (brace, variable, command substitution, globbing); builtin vs external commands.

- [ ] **Linux distributions: Fedora/RHEL, Ubuntu/Debian**
  - **Why it exists:** different organisations package Linux with different philosophies. In DevOps you will meet both families.
  - **Know at minimum:**
    - **Red Hat family:** Fedora (upstream, fast-moving) → CentOS Stream → RHEL; clones such as Rocky and AlmaLinux. Uses RPM and DNF. Amazon Linux is also in this broad family.
    - **Debian family:** Debian → Ubuntu. Uses DEB and APT.
    - Package manager and default-user differences. On cloud images the default users are typically `ec2-user` (Amazon Linux/RHEL-style) or `ubuntu` (Ubuntu).
    - Service-management and config paths are mostly the same (systemd), but some paths and tools differ.
  - 📝 **Theory to note:** upstream vs downstream; distro families and lineage; fixed vs rolling releases; LTS meaning; why enterprises pick RHEL/Ubuntu LTS.

- [ ] **Boot process: UEFI/BIOS, bootloader, kernel, initramfs, systemd**
  - **Why it exists:** when a server doesn't boot, you need to know *which stage* failed. Cloud engineers often face stuck instances.
  - **Know at minimum:**
    - Sequence: firmware (BIOS/UEFI) → POST → bootloader (GRUB2) → kernel loads → initramfs → root filesystem mounted → systemd (PID 1) → targets/services.
    - What `/boot` contains (kernel, initramfs, grub config).
    - Commands: `systemctl get-default`, `journalctl -b` (current boot logs), `dmesg | head`, `lsblk`.
    - `initramfs`: a small temporary root filesystem that loads drivers needed to mount the real root filesystem.
  - 📝 **Theory to note:** BIOS vs UEFI; MBR vs GPT; EFI System Partition; GRUB2 role; why initramfs exists; Secure Boot concept; boot stages and what failure looks like at each.

- [ ] **Environment variables and PATH**
  - **Why it exists:** a way to pass configuration to programs without hardcoding it. Heavily used in DevOps (12-factor apps, CI/CD, containers).
  - **Know at minimum:**
    - View: `env`, `printenv`, `echo $HOME`.
    - Set: `VAR=value` (shell variable only) vs `export VAR=value` (inherited by child processes).
    - **PATH:** colon-separated list of directories searched, in order, for commands. Add to it with `export PATH=$PATH:/new/dir`.
    - Make permanent by adding to `~/.bashrc` or `~/.profile`.
    - Common variables: `HOME`, `USER`, `SHELL`, `PWD`, `EDITOR`, `LANG`.
    - One-off for a single command: `VAR=value command`.
  - 📝 **Theory to note:** process inheritance of environment; shell variables vs environment variables; why PATH ordering matters (and the security risk of `.` in PATH).

- [ ] **stdin, stdout, stderr**
  - **Why it exists:** the Unix design lets small tools be connected together by giving every program standard input and output channels.
  - **Know at minimum:**
    - File descriptors: `0` = stdin, `1` = stdout, `2` = stderr.
    - Why errors are separate from normal output (you can save one and show the other).
    - `/dev/null` (discard output), `/dev/stdin`, `/dev/stdout`, `/dev/stderr`.
  - 📝 **Theory to note:** file descriptors; "everything is a file" philosophy; Unix philosophy (small tools, text streams).

- [ ] **Pipes, redirection, command chaining**
  - **Why it exists:** to combine simple tools into powerful workflows and capture output to files.
  - **Know at minimum:**
    - Redirection: `>` (overwrite), `>>` (append), `<` (input), `2>` (stderr), `2>&1` and `&>` (both).
    - Pipe `|`: send stdout of one command to stdin of another. Also `tee` to write to a file and screen.
    - Chaining: `;` (run regardless), `&&` (run if previous succeeded), `||` (run if previous failed), `&` (background).
    - Here-doc (`<<EOF`) basics and `xargs`.
    - Example pattern to understand: `cmd > out.log 2>&1`.
  - 📝 **Theory to note:** pipe mechanics (in-memory buffer between processes); order of redirections; difference between `;`, `&&`, `||`.

- [ ] **Exit codes and command substitution**
  - **Why it exists:** scripts and CI/CD pipelines decide success or failure based on exit codes; command substitution lets you use one command's output inside another.
  - **Know at minimum:**
    - `$?` holds the last exit code. `0` = success; non-zero = failure.
    - Common codes: `1` general error, `2` misuse, `126` not executable, `127` command not found, `130` Ctrl+C.
    - `$(command)` (preferred) vs backticks.
    - Example: `today=$(date +%F)`.
  - 📝 **Theory to note:** why 0 means success; how CI tools use exit codes; subshells.

- [ ] **man pages, --help, info**
  - **Why it exists:** built-in offline documentation. Being able to self-serve answers is the most valuable Linux skill.
  - **Know at minimum:**
    - `man <cmd>`, navigation (`/search`, `n`, `q`), `man -k keyword` or `apropos keyword` to search.
    - Man sections: 1 = commands, 5 = config file formats, 8 = admin commands. For example `man 5 passwd` vs `man 1 passwd`.
    - `<cmd> --help`, `info <cmd>`, `type <cmd>`, and `help cd` (for bash builtins).
  - 📝 **Theory to note:** man page sections; builtin vs external command documentation.

**🔍 Where to read / search**
- Man pages: `man bash`, `man hier`, `man bootup`, `man 7 environ`
- *The Linux Command Line* by William Shotts (free at linuxcommand.org)
- Linux Journey (linuxjourney.com), beginner-friendly explanations
- GNU Bash Reference Manual (gnu.org)
- Fedora Docs (docs.fedoraproject.org) and Red Hat's RHEL documentation
- Search keywords: *linux boot process explained*, *bash startup files login vs non-login*, *stdin stdout stderr file descriptors*, *kernel space vs user space*

---

## 2. COMMAND-LINE AND FILE OPERATIONS

- [ ] **pwd, ls, cd, mkdir, rmdir, touch**
  - **Why it exists:** the core navigation and creation commands. Everything on a headless server starts here.
  - **Know at minimum:**
    - `ls -l`, `-a`, `-h`, `-R`, `-t`; `ls -lah` as the daily driver.
    - `cd -` (previous dir), `cd ~`, `cd ..`.
    - `mkdir -p a/b/c` (create nested dirs); `rmdir` only removes empty directories.
    - `touch` creates empty files or updates timestamps.
  - 📝 **Theory to note:** working directory concept; how `ls -l` columns are laid out.

- [ ] **cp, mv, rm, cat, less, head, tail**
  - **Why it exists:** copying, moving, deleting and viewing files. Log reading depends on these.
  - **Know at minimum:**
    - `cp -r` (directories), `-p`/`-a` (preserve attributes), `-i` (ask before overwrite).
    - `mv` for both moving and renaming.
    - `rm -r`, `-f`, `-i`. **There is no recycle bin; deletion is permanent.**
    - `cat` (dump), `less` (page through: `/`, `n`, `G`, `g`, `q`), `head -n`, `tail -n`, **`tail -f`** (follow a file live, essential for logs).
  - 📝 **Theory to note:** what actually happens on `mv` within vs across filesystems (rename vs copy+delete); why `rm` removes a directory entry, not data immediately (links to inodes).

- [ ] **echo, printf, history, type, which**
  - **Why it exists:** printing output, reviewing past commands and finding out which command will actually run.
  - **Know at minimum:**
    - `echo` vs `printf` (printf is more predictable for formatting).
    - `history`, `!!`, `!n`, `Ctrl+R`.
    - `type cmd` (shows alias/builtin/file), `which cmd` (path), `command -v cmd`.
  - 📝 **Theory to note:** command lookup order (alias → function → builtin → PATH).

- [ ] **Absolute vs relative paths**
  - **Why it exists:** to refer to files from a fixed point (`/`) or from where you currently are. Scripts and cron jobs behave differently depending on which you use.
  - **Know at minimum:**
    - `/etc/hosts` (absolute) vs `../logs/app.log` (relative).
    - `.`, `..`, `~`, `-`.
    - Why cron jobs and systemd services should use absolute paths.
  - 📝 **Theory to note:** how path resolution works; current working directory of processes.

- [ ] **Hidden files and file types**
  - **Why it exists:** config files are hidden with a leading dot to keep directories uncluttered. Linux also has several kinds of file, not just "files and folders".
  - **Know at minimum:**
    - Hidden files start with `.` (`ls -a`).
    - File type is the first character in `ls -l`: `-` regular, `d` directory, `l` symlink, `c` character device, `b` block device, `s` socket, `p` pipe.
    - `file <name>` identifies the content type. Linux does not depend on extensions.
  - 📝 **Theory to note:** "everything is a file"; the file types listed above.

- [ ] **find, locate, file, stat**
  - **Why it exists:** large servers have thousands of files; you must search by name, size, age or owner.
  - **Know at minimum:**
    - `find /path -name "*.log"`, `-type f|d`, `-mtime -1`, `-size +100M`, `-user`, `-exec ... {} \;`.
    - `locate` is fast but uses a prebuilt database (updated by `updatedb`; Fedora uses `plocate`).
    - `stat` shows inode, size, permissions and the three timestamps.
    - Typical use: "find large files filling up the disk".
  - 📝 **Theory to note:** atime vs mtime vs ctime; inode metadata; find vs locate trade-off.

- [ ] **grep and regular-expression basics**
  - **Why it exists:** searching text is the most common troubleshooting action, especially in logs.
  - **Know at minimum:**
    - `grep -i` (case-insensitive), `-r` (recursive), `-n` (line numbers), `-v` (invert), `-c` (count), `-l` (file names), `-E` (extended regex), `-A/-B/-C` (context lines).
    - Regex basics: `^`, `$`, `.`, `*`, `+`, `?`, `[abc]`, `[0-9]`, `()`, `|`.
    - Use quotes around patterns.
  - 📝 **Theory to note:** basic vs extended regular expressions; greedy matching; regex vs glob (different things).

- [ ] **sort, uniq, wc, cut, tr**
  - **Why it exists:** small text-processing building blocks for summarising data from logs and command output.
  - **Know at minimum:**
    - `sort -n`, `-r`, `-k`, `-u`.
    - `uniq -c` (counts; **input must be sorted first**).
    - `wc -l` (count lines), `cut -d',' -f1`, `tr 'a-z' 'A-Z'`, `tr -d`.
    - Example pipeline: top IPs in a log = `awk '{print $1}' access.log | sort | uniq -c | sort -nr | head`.
  - 📝 **Theory to note:** text-stream processing philosophy; why uniq needs sort.

- [ ] **awk and sed fundamentals**
  - **Why it exists:** field-based and stream-based text transformations without writing a full script.
  - **Know at minimum:**
    - `awk '{print $1, $3}'`, `-F,` (set separator), `NR`, `NF`, conditions like `awk '$3 > 100'`.
    - `sed 's/old/new/g'`, `sed -n '5,10p'`, `sed '/pattern/d'`, `sed -i` (edit in place; use with care).
    - Know that they exist and can do basic one-liners. Mastery can come later.
  - 📝 **Theory to note:** stream editors; awk's pattern-action model.

- [ ] **Archives and compression: tar, gzip, xz, zip, unzip**
  - **Why it exists:** bundling many files into one and shrinking them for backups, transfers and artefacts.
  - **Know at minimum:**
    - `tar -czvf archive.tar.gz dir/` (create), `tar -xzvf archive.tar.gz` (extract), `tar -tf` (list), `-C` (extract to a directory).
    - `tar` bundles; `gzip`/`xz` compress. `.tar.gz` = both. `xz` compresses better but slower.
    - `zip -r`, `unzip`.
  - 📝 **Theory to note:** archiving vs compression; compression ratio vs speed trade-off.

- [ ] **Editors: vi/vim and nano**
  - **Why it exists:** on remote servers you may only have a terminal editor. `vi` is nearly always installed.
  - **Know at minimum:**
    - **nano:** simple; shortcuts are shown at the bottom (`Ctrl+O` save, `Ctrl+X` exit).
    - **vim:** modes (normal, insert, visual, command). Must-know: `i` (insert), `Esc`, `:w`, `:q`, `:wq`, `:q!`, `/search`, `dd`, `yy`, `p`, `u`, `gg`/`G`.
    - Set `EDITOR` variable for tools like `visudo` and `crontab -e`.
  - 📝 **Theory to note:** modal editing concept.

**🔍 Where to read / search**
- Man pages: `man ls`, `man find`, `man grep`, `man tar`, `man 7 regex`
- GNU coreutils manual (gnu.org)
- `vimtutor` (built-in interactive tutorial; run it in the terminal)
- *The Linux Command Line* (Shotts), sections on files, redirection and text processing
- Search keywords: *find command examples*, *grep regex cheat sheet*, *awk one-liners for beginners*, *tar cheat sheet*, *vim survival guide*

---

## 3. FILESYSTEM HIERARCHY

> **General note:** Linux follows the **Filesystem Hierarchy Standard (FHS)**, so every distribution puts things in predictable places. Knowing *why* each directory exists lets you find configs, logs and data on any server within seconds.

- [ ] **Root directory and directory tree**
  - **Why it exists:** one unified tree starts at `/`. There are no drive letters. Other disks and filesystems are *mounted* into this tree.
  - **Know at minimum:**
    - `/` is the root directory (not the same as `/root`, root's home).
    - Run `ls /` and be able to say what each top-level directory is for.
    - `tree -L 1 /` (may need installing) gives an overview.
  - 📝 **Theory to note:** FHS standard; single-rooted tree vs drive letters; mount points.

- [ ] **/home and /root**
  - **Why it exists:** separates user data from the system, so users can be reinstalled or backed up independently.
  - **Know at minimum:**
    - `/home/<user>` holds personal files and dotfile configs (`~/.ssh`, `~/.bashrc`, `~/.config`).
    - `/root` is the home of the root user. It is kept outside `/home` so root can log in even if `/home` is a separate partition that fails to mount.
  - 📝 **Theory to note:** why `/home` is often a separate partition/volume.

- [ ] **/etc configuration**
  - **Why it exists:** a single place for **host-wide, text-based configuration** that's easy to read, edit, version and back up.
  - **Know at minimum:**
    - Typical contents: `/etc/passwd`, `/etc/group`, `/etc/hosts`, `/etc/fstab`, `/etc/ssh/sshd_config`, `/etc/resolv.conf`, `/etc/os-release`, `/etc/sudoers`, `/etc/systemd/`, `/etc/yum.repos.d/` (Fedora/RHEL) or `/etc/apt/` (Debian/Ubuntu).
    - Don't edit blindly. Make a backup first (`cp file file.bak`).
    - Many services use `*.d` drop-in directories (for example `/etc/sudoers.d/`).
  - 📝 **Theory to note:** why Unix prefers plain-text config; the idea of infrastructure/config as code and version-controlling `/etc`.

- [ ] **/var and /var/log**
  - **Why it exists:** "variable" data that changes while the system runs. It is separated so that growing logs/databases don't fill the root filesystem or can live on their own disk.
  - **Know at minimum:**
    - `/var/log` holds logs (for example `messages`/`syslog`, `secure`/`auth.log`, app logs). Many logs are also in the systemd journal.
    - `/var/lib` holds persistent application state (for example databases, Docker data at `/var/lib/docker`).
    - `/var/cache`, `/var/spool` (queues such as mail and print), `/var/tmp`.
    - A full `/var` is a classic production incident.
  - 📝 **Theory to note:** static vs variable data; why logs and data are separated from the OS.

- [ ] **/tmp**
  - **Why it exists:** scratch space for temporary files that any user or program can write to.
  - **Know at minimum:**
    - World-writable with the **sticky bit** (`drwxrwxrwt`) so users can't delete each other's files.
    - Cleaned on reboot or periodically (on Fedora, `/tmp` is usually tmpfs, i.e. RAM-backed).
    - `/var/tmp` survives reboots. Never store anything important in `/tmp`.
  - 📝 **Theory to note:** tmpfs; sticky bit (revisited in Section 4); temporary-file security concerns.

- [ ] **/usr, /bin, /sbin and usr-merge**
  - **Why it exists:** historically `/bin` and `/sbin` held the minimal tools needed to boot and repair, while `/usr` was the larger, often separate, shareable part. Modern distributions have **merged** them.
  - **Know at minimum:**
    - `/usr/bin` (user commands), `/usr/sbin` (admin commands), `/usr/lib` (libraries), `/usr/share` (architecture-independent data, docs), `/usr/local` (software installed by the admin outside the package manager).
    - On modern Fedora/Ubuntu, `/bin` → `/usr/bin` and `/sbin` → `/usr/sbin` are **symlinks** (usr-merge). Check with `ls -l /bin`.
    - `/lib`, `/lib64` similarly point into `/usr`.
  - 📝 **Theory to note:** history behind the split (small early disks); what usr-merge solved; package-managed vs locally installed software (`/usr` vs `/usr/local`).

- [ ] **/opt**
  - **Why it exists:** a home for self-contained third-party/vendor software that doesn't follow the standard layout.
  - **Know at minimum:** Vendor tools and some bundled apps are installed in `/opt/<vendor-or-app>`. Compare with `/usr/local`.
  - 📝 **Theory to note:** package-managed vs optional add-on software conventions.

- [ ] **/dev**
  - **Why it exists:** hardware and kernel features are exposed as files, which is the "everything is a file" idea in action.
  - **Know at minimum:**
    - Disks: `/dev/sda`, `/dev/nvme0n1`; cloud disks often appear as `/dev/xvdf` or `/dev/nvme1n1`.
    - Special files: `/dev/null` (discard), `/dev/zero` (zeros), `/dev/random` and `/dev/urandom` (random data), `/dev/tty`.
    - Block vs character devices (see `ls -l /dev`).
  - 📝 **Theory to note:** device files; major/minor numbers; udev (what creates `/dev` entries); devtmpfs.

- [ ] **/proc and /sys**
  - **Why it exists:** virtual filesystems giving a live view into the kernel and processes. Nothing is stored on disk.
  - **Know at minimum:**
    - `/proc/cpuinfo`, `/proc/meminfo`, `/proc/uptime`, `/proc/<PID>/` (per-process info such as `cmdline`, `status`, `fd/`).
    - `/proc/sys/` holds tunable kernel parameters (related to `sysctl`).
    - `/sys` exposes devices and kernel objects (for example network interface stats).
    - Tools like `ps`, `top`, `free` read from `/proc`.
  - 📝 **Theory to note:** virtual/pseudo filesystems (procfs, sysfs, tmpfs, devtmpfs); how containers and monitoring tools rely on `/proc` and `/sys` (preview for Sections 12 and 15).

- [ ] **/mnt and /media**
  - **Why it exists:** conventional mount points. `/mnt` is for manually mounted filesystems; `/media` is for removable media (often auto-mounted by the desktop).
  - **Know at minimum:** Mount something temporarily to `/mnt` in a lab; `mount`, `umount`, `findmnt` (deeper in Section 10).
  - 📝 **Theory to note:** mount point concept.

- [ ] **Configuration files and application data locations**
  - **Why it exists:** knowing "where does this app keep things?" is half of troubleshooting.
  - **Know at minimum:**
    - System-wide config: `/etc`. Per-user config: `~/.config`, `~/.<app>`.
    - Data: `/var/lib/<app>`, per-user `~/.local/share`. Logs: `/var/log/<app>` or the journal. Runtime state and sockets: `/run` (tmpfs). Libraries: `/usr/lib`.
    - Also know `/boot` (kernel and bootloader), `/srv` (service data, rarely used), `/run` (volatile runtime data).
    - Habit: for any new service ask *where is its config, data, logs and PID/socket?*
  - 📝 **Theory to note:** XDG base directory spec (user config/data locations); separation of config, data and runtime state.

- [ ] **Symbolic links vs hard links**
  - **Why it exists:** let several names point to the same file, enabling version switching (`current` → `release-5`), shared files and shortcuts.
  - **Know at minimum:**
    - `ln -s target linkname` (symlink), `ln target linkname` (hard link).
    - Symlink = pointer to a path (can cross filesystems, can **dangle** if the target is deleted). Hard link = another name for the same inode (same filesystem only, survives deletion of the original name).
    - `ls -li` shows inode numbers; `readlink -f` resolves a link.
    - Real-life uses: `/bin → /usr/bin`, `/etc/alternatives`, deployment "current" symlinks.
  - 📝 **Theory to note:** inode and directory-entry model; link count; why directories can't be hard linked.

**🔍 Where to read / search**
- Man pages: `man hier` (best single page for this section), `man 5 proc`, `man 7 inode`, `man ln`
- FHS specification (refspecs.linuxfoundation.org, search "FHS 3.0")
- Linux Journey, "Filesystem" section
- Search keywords: *Linux filesystem hierarchy explained*, *usr merge Fedora*, *procfs sysfs difference*, *symlink vs hard link*, *what is an inode*

---

## 4. USERS, GROUPS AND PERMISSIONS

- [ ] **Root vs regular users**
  - **Why it exists:** a privileged account is needed for administration, but daily work should use a limited account to reduce accidental or malicious damage.
  - **Know at minimum:**
    - Root has UID 0 and can do anything. Regular users have limited rights.
    - **System accounts** (for services) vs **regular accounts**: on Fedora/RHEL/Debian/Ubuntu, regular users usually start at UID 1000.
    - Commands: `whoami`, `id`, `who`, `w`, `last`.
    - Best practice: don't log in as root; use `sudo`; cloud images usually disable direct root SSH login.
  - 📝 **Theory to note:** principle of least privilege (intro); privilege separation.

- [ ] **UID and GID**
  - **Why it exists:** the kernel identifies users and groups by **numbers**, not names. Names are just labels from `/etc/passwd` and `/etc/group`.
  - **Know at minimum:**
    - `id` shows UID, primary GID and supplementary groups.
    - Files are owned by numeric IDs. This matters when disks or volumes are moved between systems or with containers (mismatched IDs → permission problems).
    - Primary vs supplementary groups.
  - 📝 **Theory to note:** UID ranges; user private group scheme (used by Fedora/RHEL); how IDs matter for containers (preview).

- [ ] **/etc/passwd, /etc/shadow, /etc/group**
  - **Why it exists:** these are the local user database. Passwords are kept in a separate, root-only file because `/etc/passwd` must be world-readable.
  - **Know at minimum:**
    - `/etc/passwd` has 7 colon-separated fields: `name:x:UID:GID:comment:home:shell`.
    - `/etc/shadow`: hashed passwords and ageing info (root-only).
    - `/etc/group`: group names, GIDs and members.
    - Login shell `/sbin/nologin` or `/usr/sbin/nologin` for accounts that must not log in.
    - Read them with `cat`/`less`; edit using proper tools (`useradd`, `usermod`, `vipw` if needed), not by hand.
  - 📝 **Theory to note:** password hashing and why `shadow` exists; NSS (name service switch) and how users can also come from LDAP/SSSD (awareness only).

- [ ] **Create, modify and delete users and groups**
  - **Why it exists:** access control starts with accounts. Automation tools (Ansible, cloud-init) do exactly this.
  - **Know at minimum:**
    - `useradd -m -s /bin/bash -G group user` (`-m` creates home), `passwd user`, `usermod -aG group user` (**`-a` is critical**; without it existing groups are replaced), `userdel -r user`.
    - `groupadd`, `groupdel`, `gpasswd`, `chage` (password ageing).
    - Debian/Ubuntu also have `adduser` (friendlier wrapper). Fedora/RHEL: `useradd` is standard.
    - Group changes take effect on next login (or with `newgrp`).
  - 📝 **Theory to note:** how `/etc/skel` seeds new home directories; account lifecycle management.

- [ ] **sudo and su**
  - **Why it exists:** lets users run specific commands as root (or another user) with logging and without sharing the root password.
  - **Know at minimum:**
    - `sudo cmd`, `sudo -i`, `sudo -u otheruser cmd`, `sudo -l` (what am I allowed?).
    - `su user` vs `su - user` (the dash loads the user's login environment).
    - Config in `/etc/sudoers` and `/etc/sudoers.d/`, **always edit with `visudo`** (syntax check prevents lockout).
    - Admin group: `wheel` on Fedora/RHEL, `sudo` on Debian/Ubuntu.
    - sudo actions are logged (`journalctl` or `/var/log/secure` / `auth.log`).
  - 📝 **Theory to note:** why sudo is preferred over a shared root login; accountability and audit trails; `NOPASSWD` risks.

- [ ] **Read, write and execute permissions**
  - **Why it exists:** basic discretionary access control for every file and directory.
  - **Know at minimum:**
    - Read `ls -l` output: `-rwxr-xr--` = type + owner + group + others.
    - **On files:** r = read content, w = modify content, x = run as a program.
    - **On directories:** r = list names, w = create/delete/rename entries inside, **x = enter (traverse) and access items**. A missing `x` on any parent directory causes "Permission denied".
    - Deleting a file needs write permission on the **directory**, not on the file.
  - 📝 **Theory to note:** discretionary access control (DAC); how the kernel checks permissions (owner → group → others, first match wins); directory permission semantics.

- [ ] **Owner, group and others**
  - **Why it exists:** three permission classes allow sharing with a team without opening access to everyone.
  - **Know at minimum:**
    - Every file has one owner and one group. Permissions apply to **u**ser, **g**roup, **o**thers.
    - Designing shared access: put people in a common group, set group ownership on the directory, give the group the permissions.
  - 📝 **Theory to note:** how group-based collaboration is modelled; limits of the three-class model (leads to ACLs).

- [ ] **Numeric and symbolic chmod**
  - **Why it exists:** the tool to change permissions. Numeric form is common in docs, scripts and interviews.
  - **Know at minimum:**
    - Numeric: r=4, w=2, x=1. `755` = rwxr-xr-x, `644` = rw-r--r--, `600` = rw-------, `700`, `640`.
    - Symbolic: `chmod u+x file`, `g-w`, `o=r`, `a+r`.
    - `-R` for recursive (use with care). Capital `X` sets execute only on directories and files that already have it.
    - Typical: scripts `755`, config `644`, SSH private key `600`, secrets `600`/`640`.
  - 📝 **Theory to note:** octal permission representation; the difference between 777 (dangerous) and correct minimal permissions.

- [ ] **chown and chgrp**
  - **Why it exists:** change who owns a file; essential after copying files as root or deploying apps.
  - **Know at minimum:** `chown user file`, `chown user:group file`, `chown -R`, `chgrp group file`. Only root can change a file's owner.
  - 📝 **Theory to note:** why ownership of service data directories must match the service account.

- [ ] **umask**
  - **Why it exists:** defines the default permissions for newly created files and directories, so you don't have to chmod everything.
  - **Know at minimum:**
    - Subtracts bits from the base mode (666 for files, 777 for directories). `022` → files 644, dirs 755. `027`/`077` are stricter.
    - `umask` shows the current value; set in shell config or a service's unit file.
    - On Fedora/RHEL, regular users commonly have `002` due to user private groups.
  - 📝 **Theory to note:** how umask masks bits (bitwise concept); where default umask is set.

- [ ] **SUID, SGID and sticky bit**
  - **Why it exists:** special permission bits solve specific needs: temporary privilege elevation, shared group directories and protecting shared writable directories.
  - **Know at minimum:**
    - **SUID** (`4xxx`, `s` in owner x): program runs as the file's owner. Example: `/usr/bin/passwd` can update `/etc/shadow`.
    - **SGID** (`2xxx`): on files runs as the group; **on directories, new files inherit the directory's group** (very useful for shared project dirs).
    - **Sticky bit** (`1xxx`, `t`): only the owner (or root) can delete their files in the directory. Example: `/tmp` is `1777`.
    - Find SUID files: `find / -perm -4000 -type f 2>/dev/null` (security audit staple).
  - 📝 **Theory to note:** why SUID programs are a security risk; real vs effective UID; privilege escalation basics.

- [ ] **ACLs: getfacl and setfacl**
  - **Why it exists:** standard owner/group/others can't express "give user X read access" without changing the group. ACLs add fine-grained, per-user or per-group entries.
  - **Know at minimum:**
    - `getfacl file`, `setfacl -m u:alice:rw file`, `setfacl -m g:devs:rx dir`, `setfacl -x u:alice file`, `-R`, `-b` (remove all).
    - **Default ACLs** on directories (`-d`) apply to new files created within.
    - A `+` at the end of the `ls -l` permission string indicates an ACL. The ACL **mask** can limit effective permissions.
    - The filesystem must support ACLs (ext4/XFS do by default on modern systems).
  - 📝 **Theory to note:** POSIX ACLs vs traditional permissions; ACL mask; when to use ACLs vs groups.

- [ ] **Least privilege and service accounts**
  - **Why it exists:** if a service is compromised, damage is limited to what that account can do. A core security habit in DevOps.
  - **Know at minimum:**
    - Run each service as its own dedicated, non-login user: `useradd -r -s /sbin/nologin appuser` (`/usr/sbin/nologin` on Debian/Ubuntu).
    - Give the account ownership only of the directories the service needs.
    - Use limited `sudo` rules (specific commands) instead of full root access.
    - Never run web apps or app servers as root.
  - 📝 **Theory to note:** principle of least privilege; attack surface and blast radius; separation of duties; why containers also run as non-root.

- [ ] **Diagnose Permission denied errors**
  - **Why it exists:** one of the most common real-world problems. A repeatable checklist saves hours.
  - **Know at minimum (checklist):**
    1. Who am I and which groups? → `id`
    2. Who owns the file and what are its permissions? → `ls -l file`
    3. **Check every directory in the path** for `x` permission → `namei -l /full/path/to/file`
    4. Any ACLs? → `getfacl file`
    5. Is the filesystem mounted read-only or `noexec`? → `findmnt`, `mount`
    6. Immutable attribute? → `lsattr file`
    7. Did a recent group change need a re-login?
    8. If permissions look correct and it still fails, **SELinux** may be blocking (on Fedora/RHEL). Covered in Section 13; for now know to check `getenforce` and `ausearch -m avc -ts recent`.
  - 📝 **Theory to note:** the order in which Linux evaluates access (DAC, then ACL, then MAC such as SELinux); difference between a permission error and an ownership error.

**🔍 Where to read / search**
- Man pages: `man 5 passwd`, `man 5 shadow`, `man 5 group`, `man useradd`, `man usermod`, `man chmod`, `man chown`, `man 5 sudoers`, `man umask` (also bash builtin), `man acl`, `man setfacl`, `man namei`
- Red Hat RHEL documentation (docs.redhat.com), "Managing users and groups" and "Managing file system permissions" guides
- Fedora Docs (docs.fedoraproject.org), system administration section
- Linux Journey, "Users & Groups" and "Permissions" sections
- Search keywords: *linux file permissions explained*, *directory execute permission meaning*, *setuid setgid sticky bit examples*, *setfacl default ACL example*, *useradd vs adduser*, *namei -l permission denied*

---

### ✅ End of Batch 1 (Sections 1–4)

**Coming next:**
- Batch 2: Sections 5–8 (Packages, Processes and systemd, Logging, Networking)
- Batch 3: Sections 9–12 (SSH, Storage, Bash scripting, Monitoring)
- Batch 4: Sections 13–16 (Security, Git and app ops, Cloud/container concepts, Competency checks)
