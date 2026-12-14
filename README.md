<p align="center">
  <img src="img/header.svg" width="900" alt="swany@yharnam:~$ — Building resilient systems with a security-first mindset.">
</p>

<p align="center">
  <a href="https://swany75.github.io/"><img src="https://img.shields.io/badge/web-swany75.github.io-16b290?style=for-the-badge&labelColor=121a22&logo=githubpages&logoColor=00ff99" alt="Website"></a>
  <a href="https://www.linkedin.com/in/juan-dalmau/"><img src="https://img.shields.io/badge/linkedin-Juan_Dalmau-4c7cff?style=for-the-badge&labelColor=121a22&logo=linkedin&logoColor=4c7cff" alt="LinkedIn"></a>
</p>

### `$ whoami`

```yaml
name:        Juan Dalmau  # aka Swany
role:        Systems & Network Administrator (Higher VET)
studying:    Computer Engineering
experience:
  - Critical Software    # sysadmin internship · Linux/Windows, networks, services
  - IES Manacor          # IT systems & networks internship
interests:   [homelab, self-hosting, offensive security, linux ricing, automation]
mindset:     "Automate everything. Back it up. Then test the restore."
location:    Mallorca, Balearic Islands  # when not in the Nightmare of Mensis
```

### `$ tree ~/homelab`

> Self-hosting organized **by function, not by machine**: every service lives in its own LXC on Proxmox VE, storage sits on TrueNAS (RAIDZ2).

```bash
~/homelab
├── 🎬 streaming/      jellyfin · seerr
├── ⬇️  automation/     sonarr · radarr · prowlarr · bazarr · qbittorrent · cleanuparr
│                      └── quality profiles from TRaSH Guides via recyclarr (ES/CA audio first)
├── 📊 monitoring/     prometheus · grafana · alertmanager · scrutiny  ──▶ discord alerts
├── 👁️  watchdog/       uptime-kuma on a recycled laptop   # nobody watches themselves
├── 💾 backups/        daily → proxmox backup server (verified, restores tested) + zfs snapshots & scrubs
├── 🔐 security/       ssh certificates from my own CA (step-ca) · read-only tokens · no secrets in code
└── 🤖 hermes/         read-only AI agent on discord: daily report, one diagnosis thread per alert, commands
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

### `$ ls ~/projects --featured`

| | project | what it is |
|---|---|---|
| 🗡️ | [**OffSec-PyScripts**](https://github.com/Swany75/OffSec-PyScripts) | Python scripts for offensive security |
| 🐧 | [**dotfiles**](https://github.com/Swany75/dotfiles) | My Linux setup: bspwm, Qtile, Cinnamon, KDE Plasma · plus an [Oh My Posh theme](https://github.com/Swany75/omp-swany-theme) |
| 🏁 | **Hero Motorclub** *(private)* | One codebase serving several static sites: 4 languages, visual page editor, security audit & hardening, deployed on Cloudflare |

### `$ cat ~/.stack`

```ini
[systems]   linux · proxmox ve · lxc · truenas/zfs · ansible · bash
[observe]   prometheus · grafana · alertmanager · uptime kuma
[security]  step-ca · ssh certificates · python offsec tooling · hardening
[code]      python · java · javascript · m68k assembly · matlab/octave
```

---

<h3 align="center"><code>$ cat /dev/koi</code></h3>

<p align="center">
  <img src="koi/koi.gif" width="200" alt="My koi, drawn from my GitHub activity">
  <br>
  <sub>🐟 a pixel koi redrawn every night from my public GitHub activity:<br>languages color it, contributions grow it, streaks mark it.</sub>
</p>
