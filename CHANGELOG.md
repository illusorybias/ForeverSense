# Changelog

All notable changes to **ForeverSense** for **World of Warcraft: Forever (`1.60.1` / `Interface 16001`)** are documented here.

## 1.2.0 (2026-12-26 — Hunter PvP Combat Auto-Track Humanoids & Questie Standard WoW Theme Sync — FU-128)

- **Hunter PvP Combat Auto-Track Humanoids (`ForeverSenseCore.lua`, `ForeverSenseUI.lua` — `FU-128`):**
  - Added automatic **Track Humanoids (`19883`)** activation for **Hunters** (`hunterPvPHumanoids = true`, default **ON**) whenever entering PvP combat if `Track Humanoids` is not currently active — working seamlessly even when `Track Humanoids` is unchecked in normal PvE cycling or when `ForeverSense` Auto-Cycle is paused!
  - **Zero-Taint `Interface 16001` PvP Combat Detection (`FS:IsInPvPCombatContext` — Zero `COMBAT_LOG_EVENT_UNFILTERED`):**
    - **Battlegrounds & Arenas (`instType == "pvp" or "arena"`):** Immediately activates `Track Humanoids` on combat start in Warsong Gulch, Arathi Basin, Alterac Valley, and Arenas, and pre-arms `ForeverSenseSwapBtn` to `/cast !Track Humanoids` out of combat whenever Track Humanoids is inactive.
    - **Active Duels (`DUEL_INBOUNDS` / `DUEL_REQUESTED` -> `DUEL_FINISHED`):** Automatically activates `Track Humanoids` when duel combat begins (even while rested near major cities) and restores normal tracking afterward.
    - **World PvP (Horde & Alliance Parity — Pre-Lockdown Outgoing + Ambushed Multi-Target):** Hooks `PLAYER_ENTER_COMBAT`, `START_AUTOREPEAT_SPELL`, `PLAYER_REGEN_DISABLED`, `PLAYER_TARGET_CHANGED`, `NAME_PLATE_UNIT_ADDED`, `UNIT_TARGET`, `UNIT_FLAGS`, and `UNIT_PET` across `"target"`, `"pettarget"`, `"softenemy"`, `"focus"`, `"mouseover"`, `"nameplate1".."nameplate40"`, `"party1target".."party4target"`, and `"raid1target".."raid40target"` while keeping plain open-world PvE beast/mob fights **100% undisturbed**!
  - **Zero Wasted GCD, Hunter Gameplay Safety Guards & Post-Combat Restore (`FS:EvaluateHunterPvPTracking`):**
    - **Already-Active Protection:** Verifies live `C_Minimap.GetTrackingInfo`, `C_UnitAuras.GetPlayerAuraBySpellID(19883)`, and `activeKey`; if `Track Humanoids` is already active, locks it for the duration of PvP combat with **`0` extra `SetTracking` calls** (zero wasted 1.5s GCD, zero toggle-off).
    - **Hunter Cast & Feign Death Protection:** Never casts while dead/ghost or on a flight-path taxi, **never breaks `Feign Death` (`5384`)** (either during PvP combat or on post-combat `PLAYER_REGEN_ENABLED`!), and **never interrupts active hard-casts/channels** (`Aimed Shot`, `Volley`, `Revive Pet`, `Mend Pet`, `Eyes of the Beast` — deferring cleanly to `UNIT_SPELLCAST_STOP` / `UNIT_SPELLCAST_CHANNEL_STOP`).
    - **Hold in PvP Combat & Clean Post-Combat Restore (`PLAYER_REGEN_ENABLED`):** Prevents Auto-Cycle and Single-Lock from rotating off `Track Humanoids` mid-PvP fight, then cleanly restores Single-Lock (`ERR-112`) or N-way PvE Auto-Cycle as soon as PvP combat ends!
- **Settings Checkbox, `/fs pvp` Slash Command, Pill Status & Questie Theme Polish (`ForeverSenseUI.lua` — `FU-128`):**
  - Added `[x] Hunter PvP Combat: Auto-Cast Track Humanoids` checkbox in `ForeverSenseSettingsFrame` (`460 x 496`, verified `0` 2D widget/text overlaps in both themes), `/fs pvp` (`/fs hunterpvp`) slash toggle, live Hunter PvP tooltip & pill status indicators, and Questie Journey-grade `#16120E` / `#100D0A` / `#59472F` Standard WoW theme palette sync.

## 1.1.0.01 (2026-12-26 — Single-Tracker Lock Auto-Switch & Missing-Buff Recovery Hotfix — ERR-112)

- **Single-Tracker Lock Auto-Activation & Missing-Buff Recovery (`ForeverSenseCore.lua` — `ERR-112`):**
  - Fixed Single-Tracker Locked mode (`#enabled == 1`) sitting idle when the locked tracking spell is **not buffed / not present** (on login, `/reload`, death/resurrection, shapeshift, or buff cancel) or when locking down from `2+` trackers while a different tracker was active.
  - Added `FS:EnsureSingleLockedTrackerActive()` + `FS:SyncManualOverrideState()`:
    - Automatically activates the 1 locked tracking spell via `C_Minimap.SetTracking` whenever unbuffed (`activeKey == nil`) or entering Single-Lock mode — **without** blocking on `pauseInCity` or `pauseInInstance`, and returning to `0.00 ms` 0-ticker dormancy once active!
    - Eliminated the false `"Yielding (...)"` Gate #9 trap when unchecking the currently active tracker on the Quick-Toggle Icon Strip or Settings window, while still politely respecting genuine post-lock external manual overrides from Blizzard's native minimap tracking dropdown (and automatically re-loading the locked spell if that temporary buff drops!).
    - Added combat-safe / death-safe / cast-safe / flight-safe deferred activation (`_pendingSingleLock` with `0.50s` anti-spam retry throttle) firing automatically on `PLAYER_REGEN_ENABLED`, `PLAYER_ALIVE`, `PLAYER_UNGHOST`, `UNIT_SPELLCAST_STOP`, `LOOT_CLOSED`, `PLAYER_CONTROL_GAINED`, and `UPDATE_SHAPESHIFT_FORM` (including Druid Cat Form `Track Humanoids` `5225`).
- **Pill Status Clarity & Live `WOWEngine` Dual-Theme Sync (`ForeverSenseUI.lua` — `ERR-112`):**
  - Updated `ForeverSensePillFrame` and tooltip in Single-Lock mode to distinguish active lock (`Single Tracker Locked`) vs queued activation (`Click or Wait: <Tracker>`) while keeping `ForeverSenseSwapBtn` armed to `/cast <Locked Spell>`.
  - Updated `FS:GetActiveTheme()` to sync live with both `WOWEngineDB.uiTheme` and `WOWEngineDB.theme` (plus `WOWEngine.Theme:RegisterListener`).

## 1.1.0 (2026-12-17 — Universal Multi-Tracker Auto-Discovery, N-Way Cycling & Quick Icon Toggle Strip — FU-110)

- **Universal Per-Character Exclusive Spell-Tracker Auto-Discovery (`ForeverSenseCore.lua` — `FU-110`):**
  - Replaced the fixed 2-tracker check with live `C_Minimap.GetTrackingInfo(i)` (`type == "spell"`) auto-discovery + verified `1.60.1` spellbook fallback covering **Find Minerals (`2580`)**, **Find Herbs (`2383`)**, **Find Treasure (`2481`)**, **Hunter Track Beasts (`1494`) / Humanoids (`19883`) / Undead (`19884`) / Hidden (`19885`) / Elementals (`19880`) / Demons (`19878`) / Giants (`19882`) / Dragonkin (`19879`)**, **Paladin Sense Undead (`5502`)**, **Warlock Sense Demons (`5500`)**, **Druid Cat Form Track Humanoids (`5225`, gracefully skipped when not in Cat Form!)**, **Undead racial / custom Forever Track Undead**, and ANY custom WoW: Forever `1.60.1` exclusive spell tracker — while strictly ignoring non-exclusive town/service filters!
  - Automatically activates on **ANY character who knows `>= 2` exclusive spell trackers** (`0.00 ms` dormant & hidden otherwise, waking live on `SPELLS_CHANGED` / `SKILL_LINES_CHANGED` / `MINIMAP_UPDATE_TRACKING` / `UPDATE_SHAPESHIFT_FORM`).
  - **N-Way Per-Character Round-Robin Cycling (`ForeverSenseCharDB.selectedTrackers`):** Supports any custom combo per alt (e.g., *Beasts + Humanoids + Herbs*, *Minerals + Herbs + Beasts*, *Track Undead + Herbs*) across BOTH Path A (`C_Minimap.SetTracking` Auto-Cycle) and Path B (`SecureActionButtonTemplate` `/cast` Pill & `Bindings.xml` Keybind), with smart Gate #9 yield whenever the player manually turns on an excluded spell tracker and clean single-tracker lock when only `1` tracker is enabled!
- **Compact Quick-Toggle Icon Strip Below Pill (`ForeverSenseUI.lua` — `FU-110`):**
  - Added sleek docked **`ForeverSenseIconStrip`** directly beneath the pill displaying **ONLY the trackers known by this character** (up to 6 icons per row, wrapping cleanly for Hunters with 7–10+ trackers!).
  - **1-Click Visual Toggle:** Cyan border = currently active in cycle, Gold border = enabled in cycle, Dimmed/desaturated = excluded. Includes a tiny `v`/`^` collapse chevron on the pill, `/fs strip` command, mirrored dynamic checkboxes in Settings, and updated 4-Step `/fs guide`!

## 1.0.0 (2026-12-17 — Initial Full Release: Dual Mining & Herbalism Tracking Swapper — FU-108)

- **3-Layer Automatic Dual-Gatherer Detection (`ForeverSenseCore.lua`):**
  - Automatically detects **BOTH Mining (`Find Minerals` `2580`) AND Herbalism (`Find Herbs` `2383`)** via `GetSkillLineInfo`, `C_TradeSkillUI.GetAllProfessionTradeSkillLines`, and spellbook/`C_Minimap.GetTrackingInfo` fallbacks.
  - Stays **100% dormant (`0.00 ms` CPU, `0` tickers, hidden pill)** on any character without both professions and wakes automatically the moment the second gathering profession is learned (`SKILL_LINES_CHANGED` / `SPELLS_CHANGED`).
- **Dual-Path Blizzard TOS-Compliant Swapper (`ForeverSenseCore.lua`, `ForeverSenseUI.lua`, `Bindings.xml`):**
  - **Path A (Smart Auto-Cycle):** Configurable `2–10s` (default `3s`) `C_Minimap.SetTracking` cycle wrapped with `16001` `issecretvalue` + `pcall` guards and **9 automatic safety pause gates** (Combat, Casting/Gathering, Looting, Flight Paths, Dead/Ghost, AFK, Instances, Rested Cities/Inns, and yielding to any other active `type == "spell"` tracker), plus graceful fallback if `SetTracking` is ever restricted.
  - **Path B (Zero-Taint 1-Click Pill + Native Keybind):** Draggable `HIGH`-strata dual-theme tracking pill (`SecureActionButtonTemplate` pure `/cast`, zero `/run` or `/script`) with live Pickaxe/Herb icon, countdown progress bar, Right-Click Pause/Resume, and native `Bindings.xml` keybinding (`CLICK ForeverSenseSwapBtn:LeftButton`).
- **Settings, 4-Step Interactive Guide & Zero-Conflict `WOWEngine` Bridge:**
  - Added dual-theme Settings window (`/fs`), standalone Blizzard `Options -> AddOns` canvas panel, **4-Step Interactive Quick-Start Guide** (`ForeverSenseGuideFrame`, `? Guide`, `/fs guide`, `ForeverSense:ShowGuide(step)` with standalone-only first-open guard), 3-tier `IllusoryBiasHub.lua` governance, and `_G.WOWEngineModules["ForeverSense"]` single-instance bridge.
