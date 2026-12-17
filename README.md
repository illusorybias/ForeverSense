# ForeverSense — Mining & Herbalism Tracking Swapper (WoW: Forever 1.60.1)

[![WoW: Forever](https://img.shields.io/badge/WoW%3A%20Forever-1.60.1%20(16001)-00aeff)](https://github.com/illusorybias/ForeverSense) [![Blizzard TOS](https://img.shields.io/badge/Blizzard%20TOS-100%25%20Compliant-10B981)](LICENSE) [![License: MIT](https://img.shields.io/badge/License-MIT-f5a623)](LICENSE)

**ForeverSense** is a 100% free, MIT-licensed, Blizzard TOS-compliant automatic dual **Mining** (`Find Minerals`, spellID `2580`) & **Herbalism** (`Find Herbs`, spellID `2383`) tracking swapper built exclusively for **World of Warcraft: Forever (`1.60.1` / `Interface 16001`)** by **IllusoryBias**.

## Key Features

- **Automatic Dual-Gatherer Detection (`0.00 ms` Dormant Otherwise):** Uses 3-layer `16001`-safe profession detection (`GetSkillLineInfo`, `C_TradeSkillUI`, and spellbook/minimap tracking probes) to activate **ONLY** on characters who have **BOTH Mining AND Herbalism** — staying completely hidden with zero timers on every other alt and waking automatically if you learn the second profession.
- **Path A — Smart Auto-Cycle (`2–10s`, Default `3s`) With 9 Automatic Safety Pause Gates:** Cleanly alternates `Find Minerals` & `Find Herbs` out of combat via `C_Minimap.SetTracking` while automatically pausing during **Combat**, **Gathering/Casting/Channeling**, **Looting**, **Flight Paths/Flying**, **Dead/Ghost**, **AFK**, **Instances** (toggle), **Rested Cities/Inns** (toggle, default ON), and **yielding automatically** whenever you turn on another spell tracker (e.g., `Track Beasts`, `Find Treasure`, `Sense Demons`).
- **Path B — Zero-Taint 1-Click Tracking Pill & Native Keybind:** Draggable `HIGH`-strata dual-theme pill backed by `SecureActionButtonTemplate` (pure `/cast`, zero `/run` or `/script`) + native WoW Keybinding (`ESC -> Options -> Keybindings -> ForeverSense`) so you can swap instantaneously with 1 click or 1 key press.
- **Simple 4-Step Interactive Walkthrough (`/fs guide`):** Clean guided tour accessible via `? Guide`, `/fs guide`, or `WOWEngine`'s Core Tutorial Hub (`ForeverSense:ShowGuide(step)`).
- **Dual Visual Themes & Zero-Conflict `WOWEngine` Integration:** Live **IllusoryBias Navy & Gold** vs **Standard WoW** styling, 3-tier `IllusoryBiasHub.lua` minimap governance, and seamless `_G.WOWEngineModules["ForeverSense"]` single-instance bridging.

## Slash Commands

- `/fs` or `/foreversense` — Open ForeverSense Settings & Detection Status
- `/fs toggle` or `/fs pause` — Pause or Resume Smart Auto-Cycle
- `/fs interval <2-10>` — Set Auto-Cycle interval in seconds (`2`–`10s`)
- `/fs swap` — Swap tracking immediately (out of combat)
- `/fs pill` — Toggle the On-Screen Tracking Pill
- `/fs reset` — Reset Tracking Pill position to screen center
- `/fs guide` — Open the 4-Step Interactive Quick-Start Guide
- `/fs theme` — Switch IllusoryBias Navy & Gold / Standard WoW theme
- `/fs separate` — Toggle keeping a separate standalone minimap icon

## License

MIT License — see [LICENSE](LICENSE).
