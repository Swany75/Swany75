<p align="center">
  <img src="img/header.svg" width="900" alt="swany@yharnam:~$ — Building resilient systems with a security-first mindset.">
</p>

<p align="center">
  <a href="https://swany75.github.io/"><img src="https://img.shields.io/badge/web-swany75.github.io-16b290?style=for-the-badge&labelColor=121a22&logo=githubpages&logoColor=00ff99" alt="Website"></a>
  <a href="https://www.linkedin.com/in/juan-dalmau/"><img src="https://img.shields.io/badge/linkedin-Juan_Dalmau-4c7cff?style=for-the-badge&labelColor=121a22&logo=linkedin&logoColor=4c7cff" alt="LinkedIn"></a>
</p>

### `$ whoami`

<p align="center">
  <img src="img/neofetch.svg" width="900" alt="neofetch — Juan Dalmau (aka Swany) · Systems &amp; Network Administrator (Higher VET) · Computer Engineering student · internships at Critical Software and IES Manacor · homelab on Proxmox VE and TrueNAS · Mallorca">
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

```mermaid
%%{init: {'theme':'base','themeVariables':{'primaryColor':'#121a22','primaryTextColor':'#e6f1ff','primaryBorderColor':'#16b290','lineColor':'#16b290','fontFamily':'monospace'}}}%%
flowchart LR
  P[prometheus] --> A[alertmanager] --> D((discord))
  D --> H{{hermes · AI}}
  H -. read-only .-> L[homelab]
  H --> T[diagnosis thread]
  H --> R[daily report]
```

### `$ ls ~/projects --featured`

| | project | what it is |
|---|---|---|
| 🗡️ | [**OffSec-PyScripts**](https://github.com/Swany75/OffSec-PyScripts) | Python scripts for offensive security |
| 🐧 | [**dotfiles**](https://github.com/Swany75/dotfiles) | My Linux setup: bspwm, Qtile, Cinnamon, KDE Plasma · plus an [Oh My Posh theme](https://github.com/Swany75/omp-swany-theme) |
| 🏁 | **Hero Motorclub** *(private)* | One codebase serving several static sites: 4 languages, visual page editor, security audit & hardening, deployed on Cloudflare |

### `$ cat ~/.stack`

<code>[systems]</code>&nbsp;
<img src="https://img.shields.io/badge/Linux-121a22?style=for-the-badge&logo=linux&logoColor=16b290" alt="Linux">
<img src="https://img.shields.io/badge/Proxmox_VE-121a22?style=for-the-badge&logo=proxmox&logoColor=16b290" alt="Proxmox VE">
<img src="https://img.shields.io/badge/LXC-121a22?style=for-the-badge" alt="LXC">
<img src="https://img.shields.io/badge/TrueNAS_·_ZFS-121a22?style=for-the-badge&logo=truenas&logoColor=16b290" alt="TrueNAS · ZFS">
<img src="https://img.shields.io/badge/Ansible-121a22?style=for-the-badge&logo=ansible&logoColor=16b290" alt="Ansible">
<img src="https://img.shields.io/badge/Bash-121a22?style=for-the-badge&logo=gnubash&logoColor=16b290" alt="Bash">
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
<img src="https://img.shields.io/badge/Hardening-121a22?style=for-the-badge" alt="Hardening">
<br>
<code>[code]</code>&nbsp;
<img src="https://img.shields.io/badge/Python-121a22?style=for-the-badge&logo=python&logoColor=4c7cff" alt="Python">
<img src="https://img.shields.io/badge/Java-121a22?style=for-the-badge&logo=openjdk&logoColor=4c7cff" alt="Java">
<img src="https://img.shields.io/badge/JavaScript-121a22?style=for-the-badge&logo=javascript&logoColor=4c7cff" alt="JavaScript">
<img src="https://img.shields.io/badge/m68k_asm-121a22?style=for-the-badge" alt="m68k asm">
<img src="https://img.shields.io/badge/Octave-121a22?style=for-the-badge&logo=octave&logoColor=4c7cff" alt="Octave">


---

<h3 align="center"><code>$ cat /dev/koi</code></h3>

<p align="center">
  <img src="koi/koi.gif" width="200" alt="My koi, drawn from my GitHub activity">
  <br>
  <sub>🐟 a pixel koi redrawn every night from my public GitHub activity:<br>languages color it, contributions grow it, streaks mark it.</sub>
</p>
