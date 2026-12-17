# Changelog

All notable changes to **ForeverSense** for **World of Warcraft: Forever (`1.60.1` / `Interface 16001`)** are documented here.

## 1.0.0 (2026-12-17 — Initial Full Release: Dual Mining & Herbalism Tracking Swapper — FU-108)

- **3-Layer Automatic Dual-Gatherer Detection (`ForeverSenseCore.lua`):**
  - Automatically detects **BOTH Mining (`Find Minerals` `2580`) AND Herbalism (`Find Herbs` `2383`)** via `GetSkillLineInfo`, `C_TradeSkillUI.GetAllProfessionTradeSkillLines`, and spellbook/`C_Minimap.GetTrackingInfo` fallbacks.
  - Stays **100% dormant (`0.00 ms` CPU, `0` tickers, hidden pill)** on any character without both professions and wakes automatically the moment the second gathering profession is learned (`SKILL_LINES_CHANGED` / `SPELLS_CHANGED`).
- **Dual-Path Blizzard TOS-Compliant Swapper (`ForeverSenseCore.lua`, `ForeverSenseUI.lua`, `Bindings.xml`):**
  - **Path A (Smart Auto-Cycle):** Configurable `2–10s` (default `3s`) `C_Minimap.SetTracking` cycle wrapped with `16001` `issecretvalue` + `pcall` guards and **9 automatic safety pause gates** (Combat, Casting/Gathering, Looting, Flight Paths, Dead/Ghost, AFK, Instances, Rested Cities/Inns, and yielding to any other active `type == "spell"` tracker), plus graceful fallback if `SetTracking` is ever restricted.
  - **Path B (Zero-Taint 1-Click Pill + Native Keybind):** Draggable `HIGH`-strata dual-theme tracking pill (`SecureActionButtonTemplate` pure `/cast`, zero `/run` or `/script`) with live Pickaxe/Herb icon, countdown progress bar, Right-Click Pause/Resume, and native `Bindings.xml` keybinding (`CLICK ForeverSenseSwapBtn:LeftButton`).
- **Settings, 4-Step Interactive Guide & Zero-Conflict `WOWEngine` Bridge:**
  - Added dual-theme Settings window (`/fs`), standalone Blizzard `Options -> AddOns` canvas panel, **4-Step Interactive Quick-Start Guide** (`ForeverSenseGuideFrame`, `? Guide`, `/fs guide`, `ForeverSense:ShowGuide(step)` with standalone-only first-open guard), 3-tier `IllusoryBiasHub.lua` governance, and `_G.WOWEngineModules["ForeverSense"]` single-instance bridge.
