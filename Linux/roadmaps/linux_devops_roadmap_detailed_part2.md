# Linux Fundamentals Roadmap — Detailed Edition (Part 2 of 4)
**Sections 5–8: Packages, Processes and systemd, Logging, Networking**

> Same format as Part 1. Tags: **[Core]** = learn now. **[Later]** = know what it is, go deeper when needed.
> 📝 = theory topics to note down yourself.
> **Safety:** use a disposable VM for firewall changes, so you don't lock yourself out of a remote machine.

---

## 5. PACKAGE MANAGEMENT

- [ ] **Package managers and repositories** `[Core]`
  - **Why it exists:** installing software by hand means chasing dependencies, versions and updates yourself. A package manager automates install, upgrade and removal from trusted **repositories** (online catalogues of packages).
  - **Know at minimum:**
    - A *package* = files + metadata (version, dependencies, install scripts). A *repository* = a server with packages and an index.
    - Repo config locations: `/etc/yum.repos.d/*.repo` (Fedora/RHEL), `/etc/apt/sources.list` and `/etc/apt/sources.list.d/` (Debian/Ubuntu).
    - Low-level tools (`rpm`, `dpkg`) handle single package files; high-level tools (`dnf`, `apt`) handle repositories and dependencies.
  - 📝 **Theory to note:** package vs repository vs mirror; low-level vs high-level package tools; why distros ship via repos rather than a download-an-installer model.

- [ ] **Install, update, upgrade and remove packages** `[Core]`
  - **Why it exists:** the day-to-day lifecycle of server software.
  - **Know at minimum:**
    - Fedora: `sudo dnf install pkg`, `dnf remove pkg`, `dnf upgrade` (updates all), `dnf check-update`, `dnf autoremove`, `dnf history` (and `dnf history undo`).
    - Ubuntu: `sudo apt update` (refresh the package *index*, installs nothing), `apt upgrade`, `apt install pkg`, `apt remove pkg` (keeps config) vs `apt purge pkg` (removes config), `apt autoremove`.
    - Why `apt update` and `apt upgrade` are different steps.
    - Always read what the manager says it will do before confirming `y`. Use `-y` only in scripts and automation.
  - 📝 **Theory to note:** package lifecycle (install, upgrade, remove, purge); reboot-required updates (kernel); why you don't mix random repos.

- [ ] **Search packages and inspect installed versions** `[Core]`
  - **Why it exists:** you need to find the right package name and know exactly what is installed, since version mismatches cause real incidents.
  - **Know at minimum:**
    - Fedora: `dnf search term`, `dnf info pkg`, `dnf list installed`, `dnf provides /path/to/file` (which package ships this file/command?), `rpm -qa`, `rpm -qi pkg`, `rpm -ql pkg` (files of a package), `rpm -qf /path` (which package owns a file).
    - Ubuntu: `apt search`, `apt show pkg`, `apt list --installed`, `apt-cache policy pkg` (installed vs available version), `dpkg -l`, `dpkg -L pkg`, `dpkg -S /path`.
  - 📝 **Theory to note:** package naming and versioning (name-version-release.arch); how `provides`/`owns` queries work against the package database.

- [ ] **Package dependencies and signing** `[Core]`
  - **Why it exists:** packages rely on other packages; signing proves a package really came from the vendor and wasn't tampered with.
  - **Know at minimum:**
    - The manager resolves and installs dependencies automatically. "Dependency problems" or "conflicts" usually mean mixed repos or version mismatches.
    - Repos have `gpgcheck=1` (Fedora/RHEL) or signed-by keys (Debian/Ubuntu, usually under `/etc/apt/keyrings/`).
    - Never disable signature checks just to make an install work.
  - 📝 **Theory to note:** dependency resolution; GPG public-key signing; supply-chain security basics (why you only trust keys you've verified).

- [ ] **Fedora DNF and RPM** `[Core]`
  - **Why it exists:** the Red Hat family's package system. RHEL, Rocky, Alma, Fedora and Amazon Linux all use it, so skills transfer.
  - **Know at minimum:**
    - Config: `/etc/dnf/dnf.conf`, repos in `/etc/yum.repos.d/`.
    - `dnf repolist`, `dnf clean all`, `dnf makecache`, `dnf group list` / `dnf group install`.
    - Fedora recent releases use DNF5. Most commands are the same, but some subcommands differ (for example adding repos). Check with `dnf --version`.
    - `rpm -V pkg` verifies a package's files haven't changed.
  - 📝 **Theory to note:** RPM database; yum vs dnf history; Fedora → RHEL relationship (upstream/downstream).

- [ ] **Ubuntu/Debian APT and dpkg (concepts and basic commands)** `[Core]`
  - **Why it exists:** Ubuntu is among the most common cloud server images, so you must be able to work on it even if you practise on Fedora.
  - **Know at minimum:**
    - Same ideas, different commands (see above). `dpkg -i file.deb` installs a local .deb (no dependency resolving); `apt install ./file.deb` does resolve them.
    - `apt` (friendly, for humans) vs `apt-get` (stable, for scripts).
    - Unattended security updates package: `unattended-upgrades`.
  - 📝 **Theory to note:** DEB vs RPM format; Debian vs Ubuntu relationship; PPAs (awareness only).

- [ ] **Install software from vendor repositories** `[Core]`
  - **Why it exists:** the distro's repo often has an old version or lacks the tool (Docker, Terraform, AWS CLI, nginx mainline). Vendors host their own repos.
  - **Know at minimum:**
    - The flow: add the vendor's repo file (or `.list`) → import/trust the vendor's GPG key → install with the normal package manager. Updates then arrive via the normal upgrade.
    - Prefer the vendor's official documentation for the exact commands.
    - Be sceptical of `curl ... | sudo bash` installers. Read the script first.
    - Alternatives to be aware of (not to master now): Flatpak, Snap, standalone binaries in `/usr/local/bin`.
  - 📝 **Theory to note:** trust model of third-party repos; pinning/versionlock concept; why pinned versions matter in production.

- [ ] **Basic source-code installation** `[Later]`
  - **Why it exists:** when no package exists, software can be compiled from source. It is rare in cloud work because packages, containers and binaries cover most needs.
  - **Know at minimum:** the typical flow `./configure && make && sudo make install` (usually installs under `/usr/local`), and why it's harder to upgrade or remove later (the package manager doesn't track it).
  - 📝 **Theory to note:** compile vs prebuilt binary; build dependencies.

**🔍 Where to read / search**
- Man pages: `man dnf`, `man rpm`, `man apt`, `man dpkg`, `man 5 dnf.conf`
- Fedora Docs → "Software management" (docs.fedoraproject.org); DNF documentation (dnf.readthedocs.io)
- Ubuntu Server docs → "Package management" (ubuntu.com/server/docs)
- Vendor install pages, for example the Docker and AWS CLI install docs
- Search keywords: *dnf cheat sheet*, *apt vs apt-get*, *apt update vs upgrade*, *rpm query commands*, *dnf5 changes*, *add GPG key third-party repo debian signed-by*

---

## 6. PROCESSES AND SYSTEMD

- [ ] **Processes, PIDs, PPIDs and parent/child processes** `[Core]`
  - **Why it exists:** everything running on Linux is a process. Understanding the parent/child tree explains how services start, stop and get cleaned up.
  - **Know at minimum:**
    - Every process has a PID (its ID) and a PPID (its parent's ID). PID 1 is `systemd`, the ancestor of all.
    - A new process is created by **fork** (copy) then **exec** (replace with a new program).
    - `ps aux`, `ps -ef`, `pstree -p`, `echo $$` (shell's own PID).
    - Process states: `R` running, `S` sleeping, `D` uninterruptible (usually I/O wait), `T` stopped, `Z` zombie.
  - 📝 **Theory to note:** fork/exec model; process vs program vs thread; process states; PID 1 and its special role (also in containers).

- [ ] **Foreground and background jobs** `[Core]`
  - **Why it exists:** long-running commands shouldn't block your terminal.
  - **Know at minimum:** run in background with `cmd &`; pause with `Ctrl+Z`; `jobs`, `bg %1`, `fg %1`. Closing the terminal sends SIGHUP, which can kill background jobs, so use `nohup`, `disown`, `tmux` or (better) a systemd service.
  - 📝 **Theory to note:** job control; controlling terminal and session concept.

- [ ] **Daemons** `[Core]`
  - **Why it exists:** services (web servers, databases, SSH) must run in the background without a terminal, and start at boot.
  - **Know at minimum:** a daemon is a background service process, conventionally named with a trailing `d` (`sshd`, `crond`, `systemd-journald`). Today systemd manages them, so apps don't need to daemonise themselves. They run in the foreground and systemd supervises them.
  - 📝 **Theory to note:** traditional double-fork daemonisation vs modern supervised services; why containers also run apps in the foreground.

- [ ] **ps, top, htop, pgrep, pidof** `[Core]`
  - **Why it exists:** your window into what's running and what's using resources.
  - **Know at minimum:**
    - `ps aux --sort=-%mem | head` (top memory users), `ps -o pid,ppid,user,%cpu,%mem,cmd -p PID`.
    - `top` keys: `P` (sort CPU), `M` (sort memory), `1` (per-CPU), `k` (kill), `q`. Read the header: load average, CPU split (`us sy id wa st`), memory.
    - `htop` is the friendlier version (install it).
    - `pgrep -a name`, `pidof name`.
  - 📝 **Theory to note:** how `ps`/`top` get data from `/proc`; meaning of CPU states (user, system, iowait, steal).

- [ ] **Signals: SIGTERM, SIGKILL, SIGHUP** `[Core]`
  - **Why it exists:** signals are how you (or the system) politely or forcefully tell a process to do something.
  - **Know at minimum:**
    - `SIGTERM (15)`: "please shut down" (graceful; the default of `kill`). `SIGKILL (9)`: kernel kills it immediately; can't be caught, no cleanup. `SIGHUP (1)`: terminal closed, or by convention "reload your config" for many daemons. `SIGINT (2)` = `Ctrl+C`. `SIGSTOP`/`SIGCONT` pause/resume.
    - Try SIGTERM first; use SIGKILL only if it doesn't respond.
    - `kill -l` lists all signals.
  - 📝 **Theory to note:** signal handling; graceful shutdown (important for Docker/Kubernetes, which send SIGTERM then SIGKILL).

- [ ] **kill, jobs, bg, fg, nohup** `[Core]`
  - **Why it exists:** the tools for sending signals and managing jobs.
  - **Know at minimum:** `kill PID`, `kill -9 PID`, `kill -HUP PID`, `pkill name`, `killall name` (careful: behaves differently on some Unix systems), `nohup cmd &` (output goes to `nohup.out`).
  - 📝 **Theory to note:** why a service manager is preferred over `nohup` in production.

- [ ] **Process priorities: nice and renice** `[Core]`
  - **Why it exists:** lets the scheduler favour important work over background jobs (for example a backup).
  - **Know at minimum:** nice values range from -20 (highest priority) to 19 (lowest). Default 0. `nice -n 10 cmd`, `renice 10 -p PID`. Only root can lower a value (raise priority). It affects CPU scheduling, not disk or network.
  - 📝 **Theory to note:** CPU scheduling basics; why niceness doesn't fix I/O contention.

- [ ] **Zombie and orphan processes** `[Core]`
  - **Why it exists:** common interview topic and a real symptom of buggy parent processes.
  - **Know at minimum:**
    - **Zombie:** a finished child whose parent hasn't collected its exit status (shows as `Z` / `<defunct>`). It uses no CPU or memory, just a process-table entry. You can't kill a zombie. Fix by fixing or restarting the **parent**.
    - **Orphan:** a running child whose parent died. It is adopted by PID 1.
  - 📝 **Theory to note:** `wait()` system call; reaping; why PID 1 in containers must reap children (the "init" problem).

- [ ] **systemd and service units** `[Core]`
  - **Why it exists:** systemd is the init system and service manager on nearly all modern distros. It starts services in the right order, restarts them, logs them and handles boot.
  - **Know at minimum:**
    - Unit types: `.service` (a daemon), `.timer` (scheduled), `.socket`, `.mount`, `.target` (group of units), `.path`.
    - Unit file locations: `/usr/lib/systemd/system/` (from packages, don't edit), `/etc/systemd/system/` (your own and overrides, wins).
    - `systemctl list-units --type=service`, `systemctl list-unit-files`.
  - 📝 **Theory to note:** init systems history (SysV init → Upstart → systemd); what PID 1 does; why systemd is controversial (awareness only).

- [ ] **systemctl start, stop, restart, enable, disable, status** `[Core]`
  - **Why it exists:** the main interface for managing services.
  - **Know at minimum:**
    - `start`/`stop`/`restart`/`reload`: act **now**. `enable`/`disable`: control **start at boot**. They are independent; `systemctl enable --now svc` does both.
    - `systemctl status svc`: read the Active line (active/failed), the Main PID, and the recent log lines at the bottom.
    - `systemctl is-active svc`, `is-enabled svc`, `systemctl --failed`, `systemctl daemon-reload` (needed after editing unit files), `systemctl mask svc` (prevent from starting).
  - 📝 **Theory to note:** enabled = symlink in a target's `.wants/` directory; masking; difference between reload and restart.

- [ ] **Unit files and service dependencies** `[Core]`
  - **Why it exists:** a unit file describes how to run a service, and ordering/dependencies ensure (for example) the app starts after the network and database.
  - **Know at minimum:**
    - Three sections: `[Unit]` (description, `After=`, `Requires=`, `Wants=`), `[Service]` (`ExecStart=`, `User=`, `WorkingDirectory=`, `Restart=`, `Environment=`/`EnvironmentFile=`, `Type=`), `[Install]` (`WantedBy=multi-user.target`).
    - `After=` is **ordering only**; `Wants=`/`Requires=` set the dependency strength (soft vs hard). You usually need both.
    - `Type=simple` (default, long-running foreground process), `oneshot` (runs and exits), `forking` (legacy daemons).
    - Don't edit packaged units; use `systemctl edit svc` for a **drop-in override**.
  - 📝 **Theory to note:** ordering vs requirement dependencies; service types; unit file precedence.

- [ ] **Create and troubleshoot a custom systemd service** `[Core]`
  - **Why it exists:** this is *the* practical skill: turning "I can run my app in a terminal" into "it runs reliably as a service".
  - **Know at minimum:**
    - Steps: write the app/script → create `/etc/systemd/system/myapp.service` (use **absolute paths**, a dedicated `User=`, `Restart=on-failure`) → `systemctl daemon-reload` → `systemctl enable --now myapp` → check `systemctl status myapp` and `journalctl -u myapp -f`.
    - Typical failures: wrong path in `ExecStart`, script not executable, wrong user/permissions, missing environment variables, wrong working directory, app exits immediately, or the port is already in use. SELinux can also block it on Fedora (see Section 13).
    - Restart loops: `Restart=always` plus a crashing app leads to `start request repeated too quickly` (start-rate limit).
    - Validate with `systemd-analyze verify /etc/systemd/system/myapp.service`.
  - 📝 **Theory to note:** service lifecycle states; restart policies; why a service environment differs from your interactive shell (no profile, minimal PATH).

- [ ] **Boot targets and startup troubleshooting** `[Core]`
  - **Why it exists:** targets define the system state (like old "runlevels"), and troubleshooting a slow or failing boot is a classic admin task.
  - **Know at minimum:**
    - `multi-user.target` (text, server mode), `graphical.target` (GUI), `rescue.target`, `emergency.target`.
    - `systemctl get-default`, `systemctl set-default multi-user.target`, `systemctl isolate rescue.target`.
    - `systemd-analyze` and `systemd-analyze blame` (what slowed boot), `journalctl -b -p err` (errors this boot), `journalctl -b -1` (previous boot).
    - Awareness: a bad `/etc/fstab` entry is a very common cause of boot dropping to emergency mode (Section 10).
  - 📝 **Theory to note:** targets vs SysV runlevels; boot dependency graph; rescue vs emergency mode.

**🔍 Where to read / search**
- Man pages: `man ps`, `man top`, `man 7 signal`, `man kill`, `man systemctl`, `man systemd.service`, `man systemd.unit`, `man systemd.exec`, `man systemd.target`, `man systemd-analyze`
- systemd documentation (freedesktop.org/wiki/Software/systemd)
- Red Hat RHEL docs → "Managing systemd"; Fedora Docs → systemd section
- Learn Linux TV videos on systemd
- Search keywords: *create custom systemd service example*, *systemd unit file explained*, *Wants vs Requires vs After*, *zombie vs orphan process*, *Linux signals SIGTERM SIGKILL*, *systemd-analyze blame*

---

## 7. LOGGING AND TROUBLESHOOTING

- [ ] **System logs and application logs** `[Core]`
  - **Why it exists:** logs are the record of what happened. When something breaks, the answer is almost always in a log.
  - **Know at minimum:**
    - **System logs:** boot, kernel, services, logins, sudo usage. **Application logs:** what your app and web server write (access and error logs).
    - Two sources on modern distros: the **systemd journal** (binary, queried with `journalctl`) and **text files** in `/var/log`.
    - Apps either log to files, to stdout/stderr (captured by systemd or Docker), or to syslog.
  - 📝 **Theory to note:** syslog severity levels (emerg → debug, 0–7) and facilities; log levels in applications; why stdout logging is preferred for containers.

- [ ] **journalctl and systemd journal** `[Core]`
  - **Why it exists:** a central, structured, indexed log store for everything systemd runs, so you can filter by service, time and priority rather than grep many files.
  - **Know at minimum:**
    - `journalctl -u nginx`, `-b` (this boot), `-k` (kernel), `-e` (jump to end), `-x` (with explanations), `-xeu svc` (the standard "why did my service fail" command), `--no-pager`, `-o json` (structured output).
    - `journalctl --disk-usage`, `--vacuum-time=7d` / `--vacuum-size=500M`.
    - By default the journal may be **volatile** (lost on reboot) on some distros. Make it persistent with `Storage=persistent` in `/etc/systemd/journald.conf` (or create `/var/log/journal`).
  - 📝 **Theory to note:** journald vs rsyslog; structured vs plain-text logging.

- [ ] **Follow logs in real time** `[Core]`
  - **Why it exists:** you reproduce a problem while watching the log to see the exact error at that moment.
  - **Know at minimum:** `journalctl -f`, `journalctl -u svc -f`, `tail -f /var/log/file`, `tail -F` (keeps following across log rotation), `less +F file`. Combine with `grep`: `journalctl -f | grep -i error`.
  - 📝 **Theory to note:** log tailing and rotation interaction (`-f` vs `-F`).

- [ ] **Filter logs by service, priority and time** `[Core]`
  - **Why it exists:** production logs are huge, and narrowing by time and severity is essential.
  - **Know at minimum:**
    - Service: `-u svc`. Priority: `-p err` (err and worse), `-p warning..alert`. Time: `--since "1 hour ago"`, `--since "2026-11-30 10:00" --until "2026-11-30 11:00"`. Boot: `-b`, `-b -1`.
    - Combine: `journalctl -u myapp -p err --since today`.
    - Other filters: `_PID=`, `_UID=`, `_COMM=sudo`.
  - 📝 **Theory to note:** log correlation by timestamp (and why consistent time/timezone matters).

- [ ] **/var/log and common log files** `[Core]`
  - **Why it exists:** many services and distros still write plain text logs there.
  - **Know at minimum:**
    - Red Hat family (RHEL/Rocky/Alma, with rsyslog installed): `/var/log/messages` (general), `/var/log/secure` (auth/sudo/ssh). Debian/Ubuntu: `/var/log/syslog`, `/var/log/auth.log`. **Recent Fedora desktop installs may rely mostly on the journal rather than these files.**
    - Others: `/var/log/dnf.log` or `/var/log/apt/`, `/var/log/nginx/access.log` and `error.log`, `/var/log/cron`, `/var/log/audit/audit.log` (SELinux/audit), `wtmp`/`btmp` (read with `last` and `lastb`).
  - 📝 **Theory to note:** what lives in access logs vs error logs; log formats (for example the common web log format).

- [ ] **Log rotation and log retention** `[Core]`
  - **Why it exists:** unbounded logs fill the disk, a classic production outage. Rotation archives and removes old logs automatically.
  - **Know at minimum:**
    - `logrotate`: main config `/etc/logrotate.conf`, per-app rules in `/etc/logrotate.d/`. Typical directives: `daily|weekly`, `rotate 7` (keep 7), `compress`, `missingok`, `notifempty`, `copytruncate`.
    - It normally runs from a daily timer/cron. Test with `logrotate -d /etc/logrotate.d/app` (dry-run).
    - **Retention** = how long you keep logs, a business/compliance decision. Journal size is capped via `journald.conf` (`SystemMaxUse=`).
  - 📝 **Theory to note:** rotation strategies (size vs time); retention and compliance; centralised logging (awareness: CloudWatch Logs, ELK/Loki).

- [ ] **dmesg and kernel messages** `[Core]`
  - **Why it exists:** hardware, driver, disk and memory problems are reported by the kernel, not by your apps.
  - **Know at minimum:** `dmesg -T` (human timestamps), `dmesg --level=err,warn`, `journalctl -k`. Look for: disk I/O errors, filesystem errors, **OOM killer** messages (`Out of memory: Killed process`), network driver problems. On some systems `dmesg` may need `sudo`.
  - 📝 **Theory to note:** kernel ring buffer; what the OOM killer is and how it picks a process.

- [ ] **lsof and identify which process owns a file or port** `[Core]`
  - **Why it exists:** answers "what is using port 8080?" and "who has this file open?" and explains "disk is full but I deleted the big file".
  - **Know at minimum:**
    - `sudo lsof -i :8080`, `sudo ss -tulpn | grep 8080` (modern alternative), `lsof -p PID`, `lsof /path/file`, `lsof +L1` (deleted-but-still-open files that hold disk space).
    - A deleted file's space is only freed once all processes close it. Restart that process.
  - 📝 **Theory to note:** file descriptors across processes; sockets as files; link count and deletion.

- [ ] **Diagnose failed services and repeated restarts** `[Core]`
  - **Why it exists:** the most common daily ops problem.
  - **Know at minimum (checklist):**
    1. `systemctl status svc`: state, exit code/signal, last log lines.
    2. `journalctl -xeu svc`: full logs with context.
    3. Run the `ExecStart` command by hand as the same user. Does it start?
    4. Check config syntax (for example `nginx -t`, `sshd -t`).
    5. Check port conflicts (`ss -tulpn`), file permissions, missing env vars, missing directories.
    6. Check resources (disk full? out of memory? `dmesg`).
    7. Check SELinux denials (Section 13).
    8. Look at *what changed recently* (a package update, config edit, deploy).
    - Restart loops show as `Restart=` counters rising, or `start-limit-hit`; reset with `systemctl reset-failed svc`.
  - 📝 **Theory to note:** exit code vs signal termination; systemd restart/backoff behaviour.

- [ ] **Diagnose CPU, memory and disk exhaustion** `[Core]`
  - **Why it exists:** servers slow down or crash when a resource runs out, and you must quickly identify which one.
  - **Know at minimum:**
    - CPU: `top`/`htop`, `uptime` (load vs core count from `nproc`).
    - Memory: `free -h` (read the **available** column, not "free"), `ps aux --sort=-%mem | head`, check `dmesg` for OOM kills.
    - Disk: `df -h` (which filesystem is full), `du -xh --max-depth=1 / | sort -h` (what is big), `df -i` (inodes), `lsof +L1`.
    - Quick wins: rotate/compress logs, clean package caches, find the runaway process. Don't just delete random files.
  - 📝 **Theory to note:** USE method (Utilization, Saturation, Errors); page cache and why "free" memory looks low on healthy Linux.

- [ ] **Basic incident investigation workflow** `[Core]`
  - **Why it exists:** a calm, repeatable process beats panic, and it is a favourite interview question.
  - **Know at minimum:**
    1. **Define the symptom** (what exactly is broken? since when? who is affected?).
    2. **Check what changed** (deploys, config, updates, traffic).
    3. **Look at the basics:** is the service up? ports? disk? memory? CPU?
    4. **Read the logs** around the time the problem started.
    5. **Form a hypothesis, test one thing at a time**, and note what you tried.
    6. **Fix, then verify** the symptom is gone.
    7. **Document** (timeline, cause, fix, prevention).
  - 📝 **Theory to note:** incident lifecycle; root cause analysis; blameless postmortems; MTTR/MTTD (awareness).

- [ ] **(NEW) Time, timezones and NTP: timedatectl, chrony** `[Core]`
  - **Why it exists:** all servers must agree on the time. Clock drift breaks TLS certificate validation, token expiry, log correlation, scheduled jobs and distributed systems. Servers typically run in UTC.
  - **Know at minimum:**
    - `timedatectl` (shows local time, timezone, NTP sync status), `timedatectl set-timezone UTC`.
    - Fedora/RHEL use `chronyd` (check with `chronyc tracking`, `chronyc sources`); Ubuntu uses `systemd-timesyncd` (or chrony). AWS EC2 can use the Amazon Time Sync Service.
    - `date -u`, `date +%FT%T%z`.
  - 📝 **Theory to note:** NTP and stratum; why UTC for servers; clock skew effects (for example JWT/TLS/AWS API signature errors).

**🔍 Where to read / search**
- Man pages: `man journalctl`, `man journald.conf`, `man logrotate`, `man dmesg`, `man lsof`, `man 5 logrotate.conf`, `man timedatectl`, `man chronyc`
- Red Hat RHEL docs → "Troubleshooting" and "Configuring basic system settings" (logging section)
- Fedora Docs; Arch Wiki "systemd/Journal" (excellent, distro-agnostic explanations)
- Search keywords: *journalctl cheat sheet*, *logrotate example config*, *find which process uses port*, *deleted file still using disk space lsof*, *Linux OOM killer explained*, *linux troubleshooting methodology*, *chrony vs timesyncd*

---

## 8. LINUX NETWORKING

> **Troubleshooting mindset:** work **bottom-up**: interface up? → IP address? → gateway reachable? → DNS resolves? → port reachable? → application responds? Each tool below tests one layer.

- [ ] **IPv4 addressing** `[Core]`
  - **Why it exists:** every networked machine needs an address to send and receive packets. IPv4 is still dominant in cloud networking.
  - **Know at minimum:** dotted-decimal format (`192.168.1.10`), network part vs host part, how an address plus a subnet mask defines which machines are "local". Check yours with `ip -br addr`.
  - 📝 **Theory to note:** OSI vs TCP/IP model; IPv4 structure; DHCP (how addresses are assigned); NAT.

- [ ] **Basic IPv6 (awareness)** `[Later]`
  - **Why it exists:** IPv4 addresses ran out. IPv6 provides a vastly larger address space.
  - **Know at minimum:** it looks like `2001:db8::1`; `::1` is loopback; `ip -6 addr`; many cloud services support dual stack. Don't go deeper yet.
  - 📝 **Theory to note:** why IPv6 exists; address notation; link-local addresses.

- [ ] **Public and private IP addresses** `[Core]`
  - **Why it exists:** private ranges can be reused inside any network; only a limited number of public addresses exist on the internet.
  - **Know at minimum:** private (RFC 1918) ranges: `10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16`. Private hosts reach the internet through **NAT**. AWS VPCs use private ranges, and public IPs are attached to instances separately.
  - 📝 **Theory to note:** NAT (SNAT/DNAT), PAT; why private addresses aren't routable on the internet.

- [ ] **Interfaces, MAC addresses and loopback** `[Core]`
  - **Why it exists:** an interface is the machine's connection point to a network. The MAC is its link-layer identity. Loopback is the machine talking to itself.
  - **Know at minimum:**
    - `ip link`, `ip -br link`. Names like `eth0`, `ens5`, `enp0s3` (predictable naming), `lo` (loopback, `127.0.0.1`), virtual ones like `docker0`, `veth*`.
    - `localhost` vs `0.0.0.0` (all interfaces) vs a specific IP, which matters for "why can't I reach my app from outside?" (bound to `127.0.0.1` only).
    - ARP and neighbours: `ip neigh`.
  - 📝 **Theory to note:** Ethernet and MAC addresses; ARP; link layer vs network layer; loopback purpose.

- [ ] **CIDR, subnet masks and default gateways** `[Core]`
  - **Why it exists:** CIDR notation expresses network size compactly, and the gateway is the exit door to other networks. Essential for AWS VPC/subnet design.
  - **Know at minimum:**
    - `/24` = mask `255.255.255.0` = 256 addresses; `/16` = 65,536; `/32` = a single host. Number of addresses = 2^(32 − prefix).
    - Given `10.0.1.0/24`, know the network range and that cloud providers reserve some addresses (AWS reserves 5 per subnet).
    - The default gateway is where traffic goes when the destination isn't local: `ip route | grep default`.
  - 📝 **Theory to note:** subnetting by hand (do ~10 practice problems); network/broadcast addresses; CIDR vs classful addressing.

- [ ] **Routing tables** `[Core]`
  - **Why it exists:** the kernel needs rules to decide which interface and next hop to use for each destination.
  - **Know at minimum:** `ip route`, `ip route get 8.8.8.8` (which route would be used), the `default via` line, the most specific match wins. Reasoning like this also underlies AWS route tables, so it transfers directly.
  - 📝 **Theory to note:** longest-prefix match; static vs dynamic routing (awareness); route tables in AWS (for example IGW and NAT gateway routes).

- [ ] **DNS resolution and /etc/resolv.conf** `[Core]`
  - **Why it exists:** humans use names; networks use IPs. DNS translates between them, and a huge fraction of "network problems" are DNS problems.
  - **Know at minimum:**
    - `/etc/resolv.conf` lists the nameservers (often managed by `systemd-resolved` or NetworkManager, so don't hand-edit blindly). `resolvectl status` shows the real settings.
    - Tools: `dig example.com`, `dig +short A example.com`, `dig @8.8.8.8 example.com` (query a specific server), `nslookup`, `getent hosts name` (uses the same lookup path as applications).
    - Record types: A, AAAA, CNAME, MX, TXT, NS.
    - Name resolution order is controlled by `/etc/nsswitch.conf`.
  - 📝 **Theory to note:** DNS hierarchy (root → TLD → authoritative); recursive vs authoritative; TTL and caching; record types; AWS Route 53 concept (awareness).

- [ ] **/etc/hosts and hostname resolution** `[Core]`
  - **Why it exists:** a local static name-to-IP mapping that is checked before DNS (by default). Useful for tests and overrides.
  - **Know at minimum:** format `IP  hostname alias`; `hostnamectl` and `hostnamectl set-hostname`; why an unexpected `/etc/hosts` entry can cause confusing behaviour.
  - 📝 **Theory to note:** resolver order (`hosts` then `dns` in nsswitch); FQDN vs short hostname.

- [ ] **TCP vs UDP** `[Core]`
  - **Why it exists:** two transport protocols with different trade-offs, and a standard interview topic.
  - **Know at minimum:** TCP = connection-oriented, reliable, ordered (web, SSH, databases); UDP = connectionless, fast, no guarantees (DNS, streaming, VoIP). Common ports: 22 SSH, 53 DNS, 80 HTTP, 443 HTTPS, 3306 MySQL, 5432 PostgreSQL, 6379 Redis.
  - 📝 **Theory to note:** TCP three-way handshake; TCP teardown; flow control and retransmission (awareness); when apps choose UDP.

- [ ] **Ports, sockets and listening services** `[Core]`
  - **Why it exists:** an IP gets traffic to the machine; a port gets it to the right program.
  - **Know at minimum:**
    - A **socket** = IP + port + protocol. A service **listens** on a port; clients connect from an ephemeral port.
    - Ports below 1024 need root (or a capability) to bind.
    - States to recognise: `LISTEN`, `ESTABLISHED`, `TIME_WAIT`.
    - Bound address matters: `127.0.0.1:5432` (local only) vs `0.0.0.0:5432` (all interfaces).
  - 📝 **Theory to note:** well-known vs ephemeral ports; TCP states; sockets as file descriptors.

- [ ] **ip addr, ip link and ip route** `[Core]`
  - **Why it exists:** `ip` (from `iproute2`) is the modern replacement for `ifconfig`/`route`.
  - **Know at minimum:** `ip -br a`, `ip -br link`, `ip route`, `ip neigh`, `ip -s link` (packet counters). Changes made with `ip` are **temporary**. Persistent config is done via NetworkManager (`nmcli`, Fedora/RHEL) or Netplan (Ubuntu).
  - 📝 **Theory to note:** runtime vs persistent network configuration; why `ifconfig`/`netstat` are deprecated.

- [ ] **ss and netstat concepts** `[Core]`
  - **Why it exists:** shows listening ports and active connections. `ss` is the modern, faster tool; `netstat` appears in older docs.
  - **Know at minimum:** `ss -tulpn` (TCP, UDP, listening, process, numeric; use `sudo` to see process names), `ss -t state established`, `ss -s` (summary), and filter by port with `ss -tulpn | grep :80`.
  - 📝 **Theory to note:** reading socket states; what a large number of `TIME_WAIT` or `CLOSE_WAIT` suggests (awareness).

- [ ] **ping, curl, wget, dig, nslookup** `[Core]`
  - **Why it exists:** the daily-use connectivity and HTTP test tools.
  - **Know at minimum:**
    - `ping -c 4 host` tests reachability (ICMP; cloud firewalls often block it, so failure ≠ down).
    - `curl -I url` (headers), `curl -v url` (verbose, shows TLS/headers), `curl -o file url`, `curl -L` (follow redirects), `curl -s -o /dev/null -w "%{http_code}\n" url` (just the status), `curl --resolve host:443:IP url` (test a specific server).
    - `wget url` (download files).
    - DNS tools as in the DNS item.
  - 📝 **Theory to note:** ICMP; HTTP basics (methods, status codes, headers); TLS handshake (revisited in Section 13).

- [ ] **traceroute and nc** `[Core]`
  - **Why it exists:** `traceroute` shows the path and where packets stop; `nc` (netcat) tests whether a specific port is reachable or can act as a simple listener.
  - **Know at minimum:** `traceroute host` (or `tracepath`, `mtr`), `nc -zv host 443` (port check), `nc -l 9000` (listen), awareness that firewalls may silently drop probes.
  - 📝 **Theory to note:** TTL and how traceroute works; "connection refused" vs "timed out" (refused = reached the host but nothing is listening or it was actively rejected; timed out = dropped or unreachable).

- [ ] **(NEW) tcpdump basics** `[Core]`
  - **Why it exists:** shows the actual packets on the wire, the final arbiter when you ask "is the traffic even arriving?"
  - **Know at minimum:** `sudo tcpdump -i any -nn port 80`, `host 10.0.0.5`, `-c 20` (stop after 20 packets), `-w file.pcap` (save for Wireshark). Use filters. Unfiltered capture is noisy. Be careful with sensitive data in captures.
  - 📝 **Theory to note:** packet structure (headers/payload); capture filters.

- [ ] **(NEW) curl for calling and testing HTTP APIs** `[Core]`
  - **Why it exists:** in DevOps you constantly call REST APIs (health endpoints, cloud and CI/CD APIs).
  - **Know at minimum:** `curl -X POST -H "Content-Type: application/json" -d '{"k":"v"}' url`, `-H "Authorization: Bearer $TOKEN"`, `curl -s url | jq .` (pair with `jq`), status codes in scripts (`-w "%{http_code}"`), `--fail` (non-zero exit on HTTP errors), `--max-time`.
  - 📝 **Theory to note:** REST basics; HTTP status code families (2xx, 3xx, 4xx, 5xx); auth headers.

- [ ] **Diagnose DNS, routing and connection failures** `[Core]`
  - **Why it exists:** "I can't reach X" is the most frequent ticket in cloud ops.
  - **Know at minimum (bottom-up checklist):**
    1. `ip -br link` / `ip -br addr`: interface up with an IP?
    2. `ip route`: default route present?
    3. `ping <gateway>` then `ping 8.8.8.8`: IP connectivity OK?
    4. `dig example.com` / `resolvectl status`: DNS working? (If `ping 8.8.8.8` works but `ping example.com` fails → DNS.)
    5. `nc -zv host port` / `curl -v`: can you reach the port? Interpret **refused** vs **timeout**.
    6. `ss -tulpn` on the server: is it listening, and on the right address?
    7. Firewalls: local (`firewall-cmd --list-all`) and cloud (security groups, NACLs, route tables).
    8. `traceroute` / `tcpdump` when you need to see where it dies.
  - 📝 **Theory to note:** layered troubleshooting (OSI); common causes (wrong bind address, firewall, DNS, security group, missing route).

- [ ] **Linux firewall concepts** `[Core]`
  - **Why it exists:** a firewall controls which traffic may enter or leave, reducing attack surface.
  - **Know at minimum:** **default deny, allow only what's needed**; **stateful** firewalls automatically allow return traffic for established connections; rules match on source, destination, port and protocol. Host firewall (on the VM) vs network firewall (cloud security groups) are layers that both apply.
  - 📝 **Theory to note:** stateful vs stateless filtering; default policies (allow-all vs deny-all); defence in depth; compare with AWS Security Groups (stateful) and NACLs (stateless).

- [ ] **Fedora firewalld and firewall-cmd (Ubuntu: ufw awareness)** `[Core]`
  - **Why it exists:** firewalld is the default firewall manager on Fedora/RHEL, managing rules dynamically through **zones**. Ubuntu uses `ufw`.
  - **Know at minimum:**
    - `firewall-cmd --state`, `--get-active-zones`, `--list-all`.
    - Allow: `firewall-cmd --add-service=http --permanent`, `--add-port=8080/tcp --permanent`, then `firewall-cmd --reload`. **Without `--permanent` rules are runtime-only** and vanish on reload or reboot.
    - Remove: `--remove-service=...`.
    - **Always keep SSH allowed** when working remotely. Test in a VM first.
    - Ubuntu `ufw`: `ufw status`, `ufw allow 22/tcp`, `ufw enable` (allow SSH first!).
  - 📝 **Theory to note:** zones concept; runtime vs permanent configuration; services vs ports.

- [ ] **nftables and iptables concepts** `[Later]`
  - **Why it exists:** these are the kernel packet-filtering frameworks underneath firewalld/ufw (nftables is the modern one; iptables is legacy but still everywhere, including Docker and Kubernetes internals).
  - **Know at minimum:** that they exist, that firewalld/ufw are friendly front-ends, and the idea of tables, chains and rules. Be able to read `iptables -L -n` or `nft list ruleset` roughly. Learn properly when you reach Docker/Kubernetes networking.
  - 📝 **Theory to note:** Netfilter framework; chains (INPUT, OUTPUT, FORWARD); NAT table.

- [ ] **Inbound vs outbound rules** `[Core]`
  - **Why it exists:** you can restrict what comes in *and* what goes out. Outbound control limits damage from compromised hosts and data exfiltration.
  - **Know at minimum:** inbound rules are the commonly configured ones (allow 22/80/443). Outbound is often allow-all by default but locked down in strict environments. Stateful firewalls let replies through automatically. AWS Security Groups have both inbound and outbound rules.
  - 📝 **Theory to note:** ingress vs egress; least-privilege networking; why egress filtering is used in high-security setups.

**🔍 Where to read / search**
- Man pages: `man ip`, `man ss`, `man curl`, `man dig`, `man nc`, `man tcpdump`, `man firewall-cmd`, `man firewalld`, `man 5 hosts`, `man 5 nsswitch.conf`, `man resolvectl`, `man nmcli`
- Red Hat RHEL docs → "Configuring and managing networking" and "Using and configuring firewalld"
- firewalld.org documentation; Ubuntu Server docs → Networking (Netplan, ufw)
- Practice subnetting with free online subnet calculators, then verify by hand
- Cloudflare Learning Center (DNS, TCP, TLS explanations); Julia Evans' networking zines/blog posts for intuition
- Search keywords: *ip command cheat sheet*, *ss command examples*, *how DNS works*, *CIDR subnetting for beginners*, *connection refused vs timed out*, *firewall-cmd permanent vs runtime*, *tcpdump examples*, *OSI model for troubleshooting*

---

### ✅ End of Part 2 (Sections 5–8)
Next: Part 3 (Sections 9–12: SSH, Storage, Bash scripting, Monitoring)
