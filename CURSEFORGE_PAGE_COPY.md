# ForeverSense (`v1.1.0`) — CurseForge Project Description & Launch Copy Kit

- **Addon:** **ForeverSense** (`/fs`) — Standalone Module #6 of the **IllusoryBias** WoW: Forever Suite *(bundled in `WOWEngine v1.65.0+`)*
- **Target Game:** **World of Warcraft: Forever (`1.60.1` / `Interface 16001`)** *(exclusively)*
- **CurseForge Project:** [`https://www.curseforge.com/wow/addons/foreversense`](https://www.curseforge.com/wow/addons/foreversense) (**Project ID: `1881811`**)
- **GitHub Repository:** `https://github.com/illusorybias/ForeverSense`
- **License & Compliance:** **100% Free Forever (MIT)** • **Blizzard TOS-Compliant** • Zero paywalls/ads/donation popups • Zero custom in-game scripts • Zero runtime HTTP

> **Packaging Note:** Ensure `CURSEFORGE_PAGE_COPY.md` (and `branding/*`, `README.md`, `CHANGELOG.md`) remain listed in `ForeverSense/.pkgmeta` `ignore:` so only runtime addon files ship inside CurseForge ZIP packages.

---

## 1. CurseForge Short Summary / Tagline (`<= 120` Characters)

> **Paste directly into the CurseForge Project Summary field.**
> **Verified Length:** `118` characters *(strictly `<= 120` chars)*.

```text
Universal WoW: Forever (1.60.1) tracker cycler: Mining, Herbs, Hunter, Treasure, Undead & Demons + 1-click icon strip.
```

---

## 2. Ready-to-Paste CurseForge Full Project Description

> **Paste directly into the CurseForge Project Description** for **ForeverSense (`v1.1.0`)**.

```markdown
![WoW Forever 1.60.1](https://img.shields.io/badge/WoW%3A%20Forever-1.60.1%20%7C%20Interface%2016001-0A192F?style=for-the-badge&labelColor=F5A623)
![Blizzard TOS Compliant](https://img.shields.io/badge/Blizzard%20TOS-100%25%20Compliant-10B981?style=for-the-badge&labelColor=0A192F)
![Universal Multi-Tracker](https://img.shields.io/badge/Trackers-Universal%20N--Way%20%7C%200.00ms%20Dormant-00AEFF?style=for-the-badge&labelColor=0A192F)
![Dual Visual Themes](https://img.shields.io/badge/Themes-Standard%20WoW%20%26%20Modern%20Dark-F5A623?style=for-the-badge&labelColor=0A192F)
![License MIT](https://img.shields.io/badge/License-100%25%20Free%20MIT-10B981?style=for-the-badge&labelColor=0A192F)

# ForeverSense — Universal Multi-Tracker Cycler & 1-Click Icon Strip

**ForeverSense** is a lightweight, **100% free (MIT)**, Blizzard TOS-compliant universal minimap tracker cycler built **exclusively for World of Warcraft: Forever (`1.60.1` / `Interface 16001`)** by **IllusoryBias**.

Why settle for tracking one thing at a time when your character knows multiple minimap trackers? Whether you're a dual-gatherer cycling **Mining + Herbalism**, a **Hunter** hunting with **Beasts + Humanoids + Herbs**, a **Dwarf** scanning **Treasure + Minerals + Herbs**, or a **Paladin / Warlock / Druid / Undead** mixing class & profession trackers—**ForeverSense (`v1.1.0`)** auto-discovers every mutually-exclusive spell tracker your character knows, puts a **compact 1-click Quick-Toggle Icon Strip** right below your tracking pill, and cycles your custom combo cleanly with **9 automatic safety pause gates**.

---

## What's New in `v1.1.0` — Universal Multi-Tracker + Quick-Toggle Icon Strip

- **All Mutually-Exclusive Spell Trackers Supported (+ Dynamic Forever `1.60.1` Auto-Discovery):**
  - **Professions:** *Find Minerals* (Mining) & *Find Herbs* (Herbalism)
  - **Dwarf Racial:** *Find Treasure*
  - **Hunter Trackers:** *Track Beasts*, *Track Humanoids*, *Track Undead*, *Track Hidden*, *Track Elementals*, *Track Demons*, *Track Giants*, & *Track Dragonkin*
  - **Paladin / Undead / Warlock / Druid:** *Sense / Track Undead*, *Sense Demons*, & *Track Humanoids*
  - **Dynamic Auto-Discovery:** Automatically detects any mutually-exclusive WoW: Forever `1.60.1` spell tracker learned by your active character!
- **Compact Quick-Toggle Icon Strip Below the Pill (Saved Per Character):**
  - Automatically renders **ONLY the trackers known by your active character** in a crisp, compact icon row tucked directly underneath the ForeverSense pill.
  - **1-Second Custom N-Way Combos:** Click any icon to flip it **bright (active in cycle)** or **dim (excluded)**—saved independently per character!
  - Instantly build combos like **`Beasts + Humanoids + Herbs`**, **`Minerals + Herbs + Beasts`**, **`Find Treasure + Minerals + Herbs`**, or **`Sense Undead + Herbs`** without ever opening a settings menu.

---

## Core Features

- **Smart N-Way Auto-Cycle (`2–10s`, Default `3s`):**
  - Smoothly rotates through your enabled trackers via Blizzard's native `C_Minimap.SetTracking` API on a configurable `2–10` second cadence (`3s` default) so every node, chest, beast, or enemy on your route lights up your minimap.
- **9 Automatic Safety Pause Gates:**
  - Never fights your gameplay, interrupts a harvest, or overrides a manual tracker choice—auto-cycling pauses automatically whenever you are:
    1. **In Combat**
    2. **Casting or Gathering** *(mining a vein or picking an herb)*
    3. **Looting**
    4. **On a Flight Path**
    5. **Dead or a Ghost**
    6. **Inside Instances / Dungeons / Raids**
    7. **Inside Major Cities or Inns**
    8. **AFK**
    9. **Manually Using an Unselected Spell Tracker** *(automatically yields cleanly to any spell tracker you manually activate outside your current cycle until you switch back!)*
- **Zero-Taint 1-Click Pill & Native WoW Keybind:**
  - Drag the compact tracking pill + quick-toggle icon strip anywhere on your screen to see your live active tracker and pause state at a glance—or bind a native WoW keybind backed by `SecureActionButtonTemplate` for instant, combat-safe manual swaps.
- **Auto-Detected Multi-Tracker Gate (`0.00 ms` Dormant):**
  - Activates automatically ONLY on characters with **`>= 2` known mutually-exclusive spell trackers**. On characters with fewer than 2 trackers (including when bundled inside **WOWEngine**), ForeverSense stays completely hidden and **`0.00 ms` dormant**—zero clutter and zero wasted CPU.
- **Built-In 4-Step Interactive Guide (`/fs guide`):**
  - Clean in-game walkthrough covering universal N-way combos, the quick-toggle icon strip, the 9 safety pause gates, and pill/keybind setup.
- **Dual Visual Themes:**
  - Switch cleanly between **Standard WoW** and **Modern Dark** *(IllusoryBias Navy & Gold)* styling.
- **Standalone OR Bundled Inside `WOWEngine` (`v1.65.0+`):**
  - Run **ForeverSense** 100% standalone, or seamlessly integrated inside the [**WOWEngine**](https://www.curseforge.com/wow/addons/wowengine) modular suite with zero folder conflicts.

---

## Slash Commands

| Command | Action |
| :--- | :--- |
| `/fs` | Open the **ForeverSense** Settings, Active Trackers & Live Status panel |
| `/fs toggle` | Advance immediately to the next enabled tracker in your cycle |
| `/fs pause` | Manually toggle **Pause / Resume** for automatic cycling |
| `/fs guide` | Open the built-in **4-Step Interactive Guide** |
| `/fs reset` | Reset the on-screen pill/strip position and default settings |

---

## 100% Free & Blizzard TOS-Compliant

- **100% Free Forever (MIT):** No paywalls, no premium tiers, no ads, no donation popups.
- **Strictly Blizzard TOS-Compliant:** Uses Blizzard's sanctioned `C_Minimap.SetTracking` API and `SecureActionButtonTemplate` with zero custom in-game scripts, zero protected-action automation, and zero runtime HTTP calls.
- **Exclusively WoW: Forever (`1.60.1` / `Interface 16001`):** Purpose-built for Forever with zero multi-flavor bloat.

---

## Part of the 7-Addon IllusoryBias WoW: Forever Suite (100% Free & Zero-Conflict)

Run any module standalone or combine them seamlessly inside **WOWEngine**:
- **[WOWEngine](https://www.curseforge.com/wow/addons/wowengine)** (`CF 1834847`) — Flagship all-in-one WoW: Forever companion suite (Matrices, Smart Mail/Bag/Bank, Talent/Stat Caps, Merchant's Favor & 3D Vendor Alerts)
- **[Snuggies](https://www.curseforge.com/wow/addons/snuggies)** (`CF 1854001`) — Cozy Sleeping Bag XP buff & Campfire Host Hub
- **[ForeverWaves](https://www.curseforge.com/wow/addons/foreverwaves)** (`CF 1870035`) — Multi-Alt Wave Planner & Gantt Chart
- **[ForeverPort](https://www.curseforge.com/wow/addons/foreverport)** (`CF 1874018`) — Scroll of Liminal Passage Arcane Inn Network & Mage Portal Sellers
- **[ForeverBarker](https://www.curseforge.com/wow/addons/foreverbarker)** (`CF 1874152`) — Bank Barker, Enchanter, Lockpicking & Master Crafter Cooldown Marketplace
- **[ForeverSense](https://www.curseforge.com/wow/addons/foreversense)** (`CF 1881811`, *this addon!*) — Universal Multi-Tracker Cycler & 1-Click Icon Strip (Mining, Herbs, Hunter, Dwarf Treasure, Paladin/Undead, Warlock & Druid)
- **[ForeverCrest](https://www.curseforge.com/wow/addons/forevercrest)** — Hidden Crest of Lordaeron Detector for Ruins of Lordaeron
```

---

## 3. CurseForge Author UI Metadata Recommendations

| Setting | Recommended Value |
| :--- | :--- |
| **Project Name** | `ForeverSense` |
| **Short Summary / Tagline** | Paste the `118`-character tagline from **Section 1** |
| **Primary Category** | `Map & Minimap` *(or `Professions` — `Map & Minimap` + `Professions` + `Class` maximizes discovery across Hunters, Paladins, Warlocks, Druids, Dwarves & Gatherers!)* |
| **Additional Categories** | `Professions`, `Miscellaneous` |
| **Game Version** | `World of Warcraft: Forever — 1.60.1` (`Interface 16001` exclusively) |
| **License** | `MIT` (100% Free Forever) |
| **Source / Issues** | `https://github.com/illusorybias/ForeverSense` / `https://github.com/illusorybias/ForeverSense/issues` |
| **Optional Suite Cross-Links (Author UI Relations)** | `WOWEngine` (`1834847`), `Snuggies` (`1854001`), `ForeverWaves` (`1870035`), `ForeverPort` (`1874018`), `ForeverBarker` (`1874152`), `ForeverCrest` |

---

## 4. Quick Launch Blurb (Discord / `r/wowforever` — `v1.1.0` Universal Upgrade)

```markdown
🧭⛏️🌿 **ForeverSense `v1.1.0` — Universal Multi-Tracker Cycler + 1-Click Icon Strip for WoW: Forever (`1.60.1`)!**

We upgraded **ForeverSense** (`/fs`) far beyond Mining + Herbalism—it now supports **ALL mutually-exclusive spell trackers** on WoW: Forever!

• **Universal Tracker Auto-Discovery:** Works with **Mining**, **Herbalism**, Dwarf **Find Treasure**, ALL **Hunter** trackers (*Beasts, Humanoids, Undead, Hidden, Elementals, Demons, Giants, Dragonkin*), Paladin/Undead **Sense/Track Undead**, Warlock **Sense Demons**, Druid **Track Humanoids**, plus dynamic auto-discovery of any Forever `1.60.1` exclusive spell tracker.
• **NEW Compact Quick-Toggle Icon Strip Below the Pill:** Auto-shows **ONLY** trackers your current character knows—click any icon bright/dim to add or remove it from your cycle in 1 second (saved per character)! Build custom N-way combos like **`Beasts + Humanoids + Herbs`**, **`Minerals + Herbs + Beasts`**, or **`Sense Undead + Herbs`** effortlessly.
• **9 Automatic Safety Pause Gates + `0.00 ms` Dormant:** Pauses cleanly in Combat, Gathering, Looting, Flight Paths, Dead/Ghost, Instances, Cities/Inns, AFK, and yields to unselected manual trackers—and stays completely hidden (`0.00 ms`) on any character with `< 2` trackers!
• **100% Free (MIT) & Blizzard TOS-Compliant:** Zero custom in-game scripts, zero taint (`C_Minimap.SetTracking` + `SecureActionButtonTemplate`), Dual Themes (*Standard WoW* & *Modern Dark*), 4-Step Guide (`/fs guide`), standalone OR bundled inside **WOWEngine `v1.65.0+`**!

Grab it free on CurseForge (`Interface 16001` only) — drop your favorite tracking combos below!
```
