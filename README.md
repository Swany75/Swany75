<p align="center">
  <img src="img/header.svg" width="900" alt="swany@github — figlet SWANY, Juan Dalmau, and neofetch: Systems &amp; Network Administrator (Higher VET), Computer Engineering student, internships at Critical Software and IES Manacor, homelab on Proxmox VE and TrueNAS, based in Mallorca">
</p>

<p align="center">
  <a href="https://swany75.github.io/"><img src="https://img.shields.io/badge/web-swany75.github.io-16b290?style=for-the-badge&labelColor=121a22&logo=githubpages&logoColor=00ff99" alt="Website"></a>
  <a href="https://www.linkedin.com/in/juan-dalmau/"><img src="https://img.shields.io/badge/linkedin-Juan_Dalmau-4c7cff?style=for-the-badge&labelColor=121a22&logo=linkedin&logoColor=4c7cff" alt="LinkedIn"></a>
</p>

### `$ tree ~/homelab`

> Self-hosting organized **by function, not by machine**: every service lives in its own LXC on Proxmox VE, storage sits on TrueNAS (RAIDZ2).

```bash
~/homelab
├── streaming/     jellyfin · seerr
├── automation/    sonarr · radarr · prowlarr · bazarr · qbittorrent · cleanuparr
│                  └── quality profiles from TRaSH Guides via recyclarr (ES/CA audio first)
├── monitoring/    prometheus · grafana · alertmanager · scrutiny  ──▶ discord alerts
├── watchdog/      uptime-kuma on a recycled laptop   # nobody watches themselves
├── backups/       daily → proxmox backup server (verified, restores tested) + zfs snapshots & scrubs
├── security/      ssh certificates from my own CA (step-ca) · read-only tokens · no secrets in code
└── hermes/        read-only AI agent on discord  # see below
```

### `$ cat ~/homelab/map`

> Three machines: Proxmox VE runs the services, the Mac Mini runs Hermes and a recycled laptop watches everything from outside.

<p align="center">
  <img src="img/homelab/homelab.svg" width="700" alt="Homelab map: Proxmox VE runs one LXC per function: Prometheus and Grafana, Jellyfin and Seerr, the *arr stack and Proxmox Backup Server. Uptime Kuma on a laptop checks it from outside, and Hermes, an AI agent on the Mac Mini, reads it read-only.">
</p>

```diff
# roadmap
+ own network edge with OPNsense + Pi-hole
+ internal HTTPS with Caddy + step-ca
+ remote access over Tailscale
+ encrypted off-site backup
+ bigger NAS
+ homelab-as-code: the whole thing in a repo
```

### `$ systemctl status hermes`

```ini
● hermes.service - read-only AI ops agent for the homelab
     Loaded: loaded (~/homelab/hermes)
     Active: active (running)
      Tasks: daily health report · one diagnosis thread per alert · on-demand commands
     Access: read-only tokens  # it can look, it can't touch
        Via: discord
```

### `$ ls ~/projects --featured`

| | project | what it is |
|---|---|---|
| 🗡️ | [**OffSec-PyScripts**](https://github.com/Swany75/OffSec-PyScripts) | Python scripts for offensive security |
| 🐧 | [**dotfiles**](https://github.com/Swany75/dotfiles) | My Linux setup: bspwm, Qtile, Cinnamon, KDE Plasma · plus an [Oh My Posh theme](https://github.com/Swany75/omp-swany-theme) |
| 🏁 | **Hero Motorclub** *(private)* | One codebase serving several static sites: 4 languages, visual page editor, security audit & hardening, deployed on Cloudflare |

### `$ cat ~/.stack`

<code>[os]</code>&nbsp;
<img src="https://img.shields.io/badge/Arch_Linux-121a22?style=for-the-badge&logo=archlinux&logoColor=16b290" alt="Arch Linux">
<img src="https://img.shields.io/badge/Debian-121a22?style=for-the-badge&logo=debian&logoColor=16b290" alt="Debian">
<img src="https://img.shields.io/badge/Windows-121a22?style=for-the-badge&logo=data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCIgZmlsbD0iIzE2YjI5MCI%2BPHBhdGggZD0iTTAgMGgxMS40djExLjRIMHpNMTIuNiAwSDI0djExLjRIMTIuNnpNMCAxMi42aDExLjRWMjRIMHpNMTIuNiAxMi42SDI0VjI0SDEyLjZ6Ii8%2BPC9zdmc%2B" alt="Windows">
<img src="https://img.shields.io/badge/FreeBSD-121a22?style=for-the-badge&logo=freebsd&logoColor=16b290" alt="FreeBSD">
<br>
<code>[infra]</code>&nbsp;
<img src="https://img.shields.io/badge/Proxmox_VE-121a22?style=for-the-badge&logo=proxmox&logoColor=16b290" alt="Proxmox VE">
<img src="https://img.shields.io/badge/LXC-121a22?style=for-the-badge" alt="LXC">
<img src="https://img.shields.io/badge/TrueNAS_·_ZFS-121a22?style=for-the-badge&logo=truenas&logoColor=16b290" alt="TrueNAS · ZFS">
<img src="https://img.shields.io/badge/Docker-121a22?style=for-the-badge&logo=docker&logoColor=16b290" alt="Docker">
<img src="https://img.shields.io/badge/VirtualBox-121a22?style=for-the-badge&logo=virtualbox&logoColor=16b290" alt="VirtualBox">
<img src="https://img.shields.io/badge/VMware-121a22?style=for-the-badge&logo=vmware&logoColor=16b290" alt="VMware">
<img src="https://img.shields.io/badge/Ansible-121a22?style=for-the-badge&logo=ansible&logoColor=16b290" alt="Ansible">
<br>
<code>[observe]</code>&nbsp;
<img src="https://img.shields.io/badge/Prometheus-121a22?style=for-the-badge&logo=prometheus&logoColor=00ff99" alt="Prometheus">
<img src="https://img.shields.io/badge/Alertmanager-121a22?style=for-the-badge&logo=prometheus&logoColor=00ff99" alt="Alertmanager">
<img src="https://img.shields.io/badge/Grafana-121a22?style=for-the-badge&logo=grafana&logoColor=00ff99" alt="Grafana">
<img src="https://img.shields.io/badge/Uptime_Kuma-121a22?style=for-the-badge&logo=uptimekuma&logoColor=00ff99" alt="Uptime Kuma">
<br>
<code>[security]</code>&nbsp;
<img src="https://img.shields.io/badge/step--ca_·_SSH_certs-121a22?style=for-the-badge" alt="step-ca · SSH certs">
<img src="https://img.shields.io/badge/Python_offsec-121a22?style=for-the-badge&logo=python&logoColor=ff3f5f" alt="Python offsec">
<img src="https://img.shields.io/badge/OSINT-121a22?style=for-the-badge" alt="OSINT">
<img src="https://img.shields.io/badge/Hardening-121a22?style=for-the-badge" alt="Hardening">
<br>
<code>[code]</code>&nbsp;
<img src="https://img.shields.io/badge/Python-121a22?style=for-the-badge&logo=python&logoColor=4c7cff" alt="Python">
<img src="https://img.shields.io/badge/Bash-121a22?style=for-the-badge&logo=gnubash&logoColor=4c7cff" alt="Bash">
<img src="https://img.shields.io/badge/PowerShell-121a22?style=for-the-badge" alt="PowerShell">
<img src="https://img.shields.io/badge/SQL-121a22?style=for-the-badge&logo=mysql&logoColor=4c7cff" alt="SQL">
<img src="https://img.shields.io/badge/Java-121a22?style=for-the-badge&logo=openjdk&logoColor=4c7cff" alt="Java">
<img src="https://img.shields.io/badge/JavaScript-121a22?style=for-the-badge&logo=javascript&logoColor=4c7cff" alt="JavaScript">
<img src="https://img.shields.io/badge/PHP-121a22?style=for-the-badge&logo=php&logoColor=4c7cff" alt="PHP">
<img src="https://img.shields.io/badge/HTML5-121a22?style=for-the-badge&logo=html5&logoColor=4c7cff" alt="HTML5">
<img src="https://img.shields.io/badge/CSS-121a22?style=for-the-badge&logo=css&logoColor=4c7cff" alt="CSS">
<img src="https://img.shields.io/badge/m68k_asm-121a22?style=for-the-badge" alt="m68k asm">
<img src="https://img.shields.io/badge/Octave-121a22?style=for-the-badge&logo=octave&logoColor=4c7cff" alt="Octave">
<br>
<code>[tools]</code>&nbsp;
<img src="https://img.shields.io/badge/Git-121a22?style=for-the-badge&logo=git&logoColor=9fb1c1" alt="Git">
<img src="https://img.shields.io/badge/Obsidian-121a22?style=for-the-badge&logo=obsidian&logoColor=9fb1c1" alt="Obsidian">
<br>
<code>[learning]</code>&nbsp;
<img src="https://img.shields.io/badge/macOS-121a22?style=for-the-badge&logo=apple&logoColor=f6d365" alt="macOS">
<img src="https://img.shields.io/badge/AWS-121a22?style=for-the-badge" alt="AWS">

### `$ ls ~/certs`

```bash
~/certs
├── cisco/        introduction-to-cybersecurity · python-essentials-1
│                 network-defense  # EuroCyberRace 2024
└── mastermind/   how-to-protect-yourself-online · intro-to-osint · intro-to-social-engineering
```

---

<h3 align="center"><code>$ cat /dev/koi</code></h3>

<p align="center">
  <img src="koi/koi.gif" width="420" alt="My koi, drawn from my GitHub activity">
  <br>
  <sub>🐟 a pixel koi redrawn every night from my public GitHub activity:<br>languages color it, contributions grow it, streaks mark it.</sub>
</p>
