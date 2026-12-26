# ForeverSense — Universal Multi-Tracker Swapper (WoW: Forever 1.60.1)

[![WoW: Forever](https://img.shields.io/badge/WoW%3A%20Forever-1.60.1%20(16001)-00aeff)](https://github.com/illusorybias/ForeverSense) [![CurseForge](https://img.shields.io/badge/CurseForge-1881811-F16436)](https://www.curseforge.com/wow/addons/foreversense) [![Blizzard TOS](https://img.shields.io/badge/Blizzard%20TOS-100%25%20Compliant-10B981)](LICENSE) [![License: MIT](https://img.shields.io/badge/License-MIT-f5a623)](LICENSE)

**ForeverSense** is a 100% free, MIT-licensed, Blizzard TOS-compliant universal exclusive spell-tracker swapper built exclusively for **World of Warcraft: Forever (`1.60.1` / `Interface 16001`)** by **IllusoryBias**.

- **CurseForge:** [ForeverSense (`CF 1881811`)](https://www.curseforge.com/wow/addons/foreversense)
- **GitHub:** [illusorybias/ForeverSense](https://github.com/illusorybias/ForeverSense)

## Key Features

- **Universal Per-Character Auto-Discovery (`0.00 ms` Dormant Otherwise):** Automatically discovers ALL mutually-exclusive `type == "spell"` trackers known by each character — **Find Minerals (`2580`)**, **Find Herbs (`2383`)**, **Hunter Track Beasts / Humanoids / Undead / Hidden / Elementals / Demons / Giants / Dragonkin**, **Undead Track Undead**, **Paladin Sense Undead**, **Warlock Sense Demons**, **Dwarf Find Treasure**, **Druid Cat Track Humanoids** (shapeshift-safe!), and any custom WoW: Forever tracker. Activates automatically ONLY when `>= 2` exclusive trackers are known!
- **Hunter PvP Combat Auto-Track Humanoids (`v1.2.0` — `FU-128`):** Automatically activates **Track Humanoids (`19883`)** for **Hunters** whenever PvP combat starts (Battlegrounds, Arenas, Duels, or World PvP vs enemy players — even if `Track Humanoids` is unchecked in your PvE icon strip!), holds it throughout the fight with **zero wasted GCD** if already active, **never interrupts `Aimed Shot` / `Volley` / `Mend Pet`**, **never breaks `Feign Death` (`5384`)**, ignores plain PvE mobs, and cleanly restores your PvE Single-Lock or N-Way rotation when combat ends!
- **Compact Quick-Toggle Icon Strip Below Pill (`v1.2.0`):** Shows **ONLY the trackers relevant to this character** right beneath the draggable pill! Click any icon to toggle it IN or OUT of your custom N-way rotation (Cyan = active now, Gold = in cycle, Dimmed = excluded), or lock onto **1 specific tracking spell** (`Single Tracker Locked`) to auto-load and recover that missing buff after login, death/resurrection, shapeshifting, or combat (`0.00 ms` dormant once active!), saved per character, with a 1-click `v`/`^` collapse chevron!
- **Path A — Smart N-Way Auto-Cycle (`2–10s`, Default `3s`) With 9 Automatic Safety Pause Gates:** Smoothly rotates round-robin through your chosen combo (e.g., *Beasts + Humanoids + Herbs* or *Minerals + Herbs + Beasts*) while automatically pausing during **Combat**, **Gathering/Casting**, **Looting**, **Flight Paths**, **Dead/Ghost**, **AFK**, **Instances** (toggle), **Rested Cities/Inns** (toggle), and **yielding politely** whenever you manually activate an excluded spell tracker!
- **Path B — Zero-Taint 1-Click Pill & Native Keybind:** Draggable `HIGH`-strata dual-theme pill backed by `SecureActionButtonTemplate` (pure `/cast`, zero `/run` or `/script`) + native WoW Keybinding (`ESC -> Options -> Keybindings -> ForeverSense`) cycling cleanly through your enabled list!
- **Simple 4-Step Interactive Walkthrough (`/fs guide`):** Guided setup accessible via `? Guide`, `/fs guide`, or `WOWEngine`'s Core Tutorial Hub (`ForeverSense:ShowGuide(step)`).

## Slash Commands

- `/fs` or `/foreversense` — Open ForeverSense Settings & Per-Character Trackers
- `/fs toggle` or `/fs pause` — Pause or Resume Smart Auto-Cycle
- `/fs pvp` or `/fs hunterpvp` — Toggle Hunter PvP Combat Auto-Track Humanoids (`on` / `off`)
- `/fs strip` — Show or Hide the Quick Icon Toggle Strip below the pill
- `/fs interval <2-10>` — Set Auto-Cycle interval in seconds (`2`–`10s`)
- `/fs swap` — Cycle to next enabled tracker immediately (out of combat)
- `/fs pill` — Toggle the On-Screen Tracking Pill
- `/fs reset` — Reset Tracking Pill position to screen center
- `/fs guide` — Open the 4-Step Interactive Quick-Start Guide
- `/fs theme` — Switch IllusoryBias Navy & Gold / Standard WoW theme

## License

MIT License — see [LICENSE](LICENSE).
