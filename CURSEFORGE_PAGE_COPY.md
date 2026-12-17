# ForeverSense — CurseForge Project Description & Launch Copy Kit

- **Addon:** **ForeverSense** (`/fs`) — Standalone Module #6 of the **IllusoryBias** WoW: Forever Suite
- **Target Game:** **World of Warcraft: Forever (`1.60.1` / `Interface 16001`)** *(exclusively)*
- **GitHub Repository:** `https://github.com/illusorybias/ForeverSense`
- **License & Compliance:** **100% Free Forever (MIT)** • **Blizzard TOS-Compliant** • Zero paywalls/ads/donation popups • Zero custom in-game scripts • Zero runtime HTTP

> **Packaging Note:** Add `CURSEFORGE_PAGE_COPY.md` (and `branding/*`, `README.md`, `CHANGELOG.md`) to `ForeverSense/.pkgmeta` `ignore:` so only runtime addon files ship inside CurseForge ZIP packages.

---

## 1. CurseForge Short Summary / Tagline (`<= 120` Characters)

> **Paste directly into the CurseForge Project Summary field.**
> **Verified Length:** `118` characters *(strictly `<= 120` chars)*.

```text
Smart Mining ↔ Herbalism tracker for WoW: Forever (1.60.1): auto-cycle with 9 safety pauses + zero-taint 1-click swap.
```

---

## 2. Ready-to-Paste CurseForge Full Project Description

> **Paste directly into the CurseForge Project Description** for **ForeverSense**.

```markdown
![WoW Forever 1.60.1](https://img.shields.io/badge/WoW%3A%20Forever-1.60.1%20%7C%20Interface%2016001-0A192F?style=for-the-badge&labelColor=F5A623)
![Blizzard TOS Compliant](https://img.shields.io/badge/Blizzard%20TOS-100%25%20Compliant-10B981?style=for-the-badge&labelColor=0A192F)
![Zero Taint](https://img.shields.io/badge/Tracking-Zero%20Taint%20%7C%200.00ms%20Dormant-00AEFF?style=for-the-badge&labelColor=0A192F)
![Dual Visual Themes](https://img.shields.io/badge/Themes-Standard%20WoW%20%26%20Modern%20Dark-F5A623?style=for-the-badge&labelColor=0A192F)
![License MIT](https://img.shields.io/badge/License-100%25%20Free%20MIT-10B981?style=for-the-badge&labelColor=0A192F)

# ForeverSense — Smart Mining ↔ Herbalism Tracking Swapper

**ForeverSense** is a lightweight, **100% free (MIT)**, Blizzard TOS-compliant dual-gatherer tracking swapper built **exclusively for World of Warcraft: Forever (`1.60.1` / `Interface 16001`)** by **IllusoryBias**.

Dual-gathering **Mining + Herbalism** across Azeroth shouldn't mean constantly clicking your minimap tracking menu—or riding right past a **Rich Thorium Vein** or **Black Lotus** because the wrong tracker was active. **ForeverSense** automatically detects dual gatherers, cycles smoothly between **Find Minerals** and **Find Herbs** with **9 automatic safety pause gates**, and gives you a movable, zero-taint **1-click pill + native WoW keybind** whenever you want instant manual control.

---

## Key Features

- **Smart Auto-Cycle (`2–10s`, Default `3s`):**
  - Cleanly alternates between **Find Minerals** and **Find Herbs** via Blizzard's native `C_Minimap.SetTracking` API on a configurable `2–10` second cadence (`3s` default) so every node on your route appears on your minimap.
- **9 Automatic Safety Pause Gates:**
  - Never fights your gameplay, interrupts a harvest, or overrides another tracker—auto-cycling pauses automatically whenever you are:
    1. **In Combat**
    2. **Casting or Gathering** *(mining a vein or picking an herb)*
    3. **Looting**
    4. **On a Flight Path**
    5. **Dead or a Ghost**
    6. **Inside Instances / Dungeons / Raids**
    7. **Inside Major Cities or Inns**
    8. **AFK**
    9. **Using Another Spell Tracker** *(automatically yields to **Track Beasts**, **Find Treasure**, **Sense Demons**, **Track Humanoids**, etc. until you switch back!)*
- **Zero-Taint 1-Click Pill & Native WoW Keybind:**
  - Drag the compact on-screen tracking pill anywhere on your screen to see your live active tracker and pause state at a glance—or bind a native WoW keybind backed by `SecureActionButtonTemplate` for instant, combat-safe manual swaps.
- **Auto-Detected Dual-Gatherer Gate (`0.00 ms` Dormant):**
  - Automatically checks if your logged-in character actually knows **both Mining and Herbalism**. On non-dual-gatherer alts (including when bundled inside **WOWEngine**), ForeverSense stays completely hidden and **`0.00 ms` dormant**—zero screen clutter and zero wasted CPU.
- **Built-In 4-Step Interactive Guide (`/fs guide`):**
  - Clean in-game walkthrough covering auto-cycle timing, the 9 automatic pause gates, pill & keybind setup, and theme/suite preferences.
- **Dual Visual Themes:**
  - Switch cleanly between **Standard WoW** and **Modern Dark** *(IllusoryBias Navy & Gold)* styling to match the rest of your UI.
- **Standalone OR Bundled Inside `WOWEngine`:**
  - Run **ForeverSense** 100% standalone, or seamlessly integrated inside the [**WOWEngine**](https://www.curseforge.com/wow/addons/wowengine) modular suite with zero folder conflicts.

---

## Slash Commands

| Command | Action |
| :--- | :--- |
| `/fs` | Open the **ForeverSense** Settings & Live Status panel |
| `/fs toggle` | Swap tracking immediately between **Mining** and **Herbalism** |
| `/fs pause` | Manually toggle **Pause / Resume** for automatic cycling |
| `/fs guide` | Open the built-in **4-Step Interactive Guide** |
| `/fs reset` | Reset the on-screen pill position and default settings |

---

## 100% Free & Blizzard TOS-Compliant

- **100% Free Forever (MIT):** No paywalls, no premium tiers, no ads, no donation popups.
- **Strictly Blizzard TOS-Compliant:** Uses Blizzard's sanctioned `C_Minimap.SetTracking` API and `SecureActionButtonTemplate` with zero custom in-game scripts, zero protected-action automation, and zero runtime HTTP calls.
- **Exclusively WoW: Forever (`1.60.1` / `Interface 16001`):** Purpose-built for Forever with zero multi-flavor bloat.

---

## Part of the IllusoryBias WoW: Forever Suite (100% Free & Zero-Conflict)

Run any module standalone or combine them seamlessly inside **WOWEngine**:
- **[WOWEngine](https://www.curseforge.com/wow/addons/wowengine)** (`CF 1834847`) — All-in-one WoW: Forever companion suite (Matrices, Smart Mail/Bag/Bank, Talent/Stat Caps, Merchant's Favor & 3D Vendor Alerts)
- **[Snuggies](https://www.curseforge.com/wow/addons/snuggies)** (`CF 1854001`) — Cozy Sleeping Bag XP buff & Campfire Host Hub
- **[ForeverWaves](https://www.curseforge.com/wow/addons/foreverwaves)** (`CF 1870035`) — Multi-Alt Wave Planner & Gantt Chart
- **[ForeverPort](https://www.curseforge.com/wow/addons/foreverport)** (`CF 1874018`) — Scroll of Liminal Passage Arcane Inn Network & Mage Portal Sellers
- **[ForeverBarker](https://www.curseforge.com/wow/addons/foreverbarker)** (`CF 1874152`) — Bank Barker, Enchanter, Lockpicking & Master Crafter Cooldown Marketplace
```

---

## 3. CurseForge Author UI Metadata Recommendations

| Setting | Recommended Value |
| :--- | :--- |
| **Project Name** | `ForeverSense` |
| **Short Summary / Tagline** | Paste the `118`-character tagline from **Section 1** |
| **Primary Category** | `Professions` |
| **Additional Category** | `Map & Minimap` |
| **Game Version** | `World of Warcraft: Forever — 1.60.1` (`Interface 16001` exclusively) |
| **License** | `MIT` (100% Free Forever) |
| **Source / Issues** | `https://github.com/illusorybias/ForeverSense` / `https://github.com/illusorybias/ForeverSense/issues` |
| **Optional Suite Cross-Links (Author UI Relations)** | `WOWEngine` (`1834847`), `Snuggies` (`1854001`), `ForeverWaves` (`1870035`), `ForeverPort` (`1874018`), `ForeverBarker` (`1874152`) |

---

## 4. Quick Launch Blurb (Discord / `r/wowforever`)

```markdown
⛏️🌿 **ForeverSense (`v1.0.0`) — Smart Mining ↔ Herbalism Tracker for WoW: Forever (`1.60.1`)!**

Dual-gathering **Mining + Herbalism**? Stop clicking your minimap dropdown every 5 seconds—or riding right past a Rich Thorium Vein or Black Lotus!

**ForeverSense** (`/fs`) by **IllusoryBias** is **100% free (MIT)** and **Blizzard TOS-compliant**:
• **Smart Auto-Cycle (`2–10s`, default `3s`):** Smoothly swaps between Find Minerals and Find Herbs via `C_Minimap.SetTracking`.
• **9 Automatic Safety Pause Gates:** Pauses cleanly in Combat, Casting/Gathering, Looting, Flight Paths, Dead/Ghost, Instances, Major Cities/Inns, AFK, and automatically yields to other spell trackers (*Track Beasts*, *Find Treasure*, *Sense Demons*, etc.).
• **Zero-Taint 1-Click Pill + Native Keybind:** Instant manual toggle (`SecureActionButtonTemplate`) + built-in **4-Step Guide** (`/fs guide`) & **Dual Themes** (*Standard WoW* & *Modern Dark*).
• **Auto-Detected Dual-Gatherer Gate:** Stays hidden & **`0.00 ms` dormant** on alts without both professions—runs standalone or bundled zero-conflict inside **WOWEngine**!

Grab it free on CurseForge (`Interface 16001` only) — feedback always welcome!
```
