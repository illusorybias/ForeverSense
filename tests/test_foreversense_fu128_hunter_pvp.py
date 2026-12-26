#!/usr/bin/env python3
"""
ForeverSense v1.2.0 (FU-128) Comprehensive Hunter PvP Combat Auto-Track Humanoids,
ERR-112 Regression, C++ rawequal Widget & Dual-Theme 2D Bounding-Box Verification Suite.

Verifies:
  0. lua_validator.py (0 errors), Rule 10.1/10.3 v1.2.0 sync across .toc/Core/CHANGELOG/README,
     zero COMBAT_LOG_EVENT_UNFILTERED, zero /run or /script, and .pkgmeta ignores tests/.
  1. Hunter in Battleground (instType == "pvp") & Arena ("arena") starting combat with Find Herbs /
     Track Beasts / nil active -> pre-arms /cast !Track Humanoids out of combat, immediately activates
     Track Humanoids (19883) on combat start, holds throughout combat (0 cycling away), and makes
     0 extra SetTracking calls when Track Humanoids is ALREADY active (0 wasted GCD / 0 toggle-off).
  2. World PvP Outgoing Attack (Horde Hunter -> Alliance enemy & Alliance Hunter -> Horde enemy)
     via START_AUTOREPEAT_SPELL / PLAYER_ENTER_COMBAT pre-lockdown -> switches immediately even when
     Track Humanoids is unchecked in PvE icon strip or userPaused == true, plus Active Duels!
  3. World PvP Ambushed (PLAYER_REGEN_DISABLED + hostile player on nameplate3 / pettarget, plus
     delayed 0.2s NAME_PLATE_UNIT_ADDED) -> switches to Track Humanoids, whereas PvP-flagged Hunter
     fighting a plain PvE wolf (even with an out-of-combat enemy player nearby) does NOT switch!
  4. Hunter hard-casting Aimed Shot or channeling Volley on PvP combat entry -> does NOT interrupt
     the cast/channel, then immediately activates Track Humanoids on UNIT_SPELLCAST_STOP / CHANNEL_STOP!
  5. Hunter in Feign Death (spellID = 5384) during PvP combat AND on post-combat PLAYER_REGEN_ENABLED ->
     NEVER calls SetTracking or breaks Feign Death, restoring cleanly once Feign Death ends!
  6. Post-combat (PLAYER_REGEN_ENABLED) clean restoration to Single-Lock (ERR-112) & N-Way PvE cycling,
     non-Hunter Druid Cat Form (5225) isolation, /fs pvp & Settings checkbox toggle, ADDON_ACTION_BLOCKED
     gold pill fallback, <= 255B macro check, rawequal(self, widget), and 0 2D overlaps in both themes!
"""
from __future__ import annotations

import re
import sys
from pathlib import Path
from lupa import LuaRuntime

FS_ROOT = Path(r"C:\Users\gerdt\Github\ForeverSense")
WOWENGINE_ROOT = Path(r"C:\Users\gerdt\Github\WOWEngine")
sys.path.insert(0, str(WOWENGINE_ROOT / "agent"))
import lua_validator  # noqa: E402

PASS_COUNT = 0


def check(cond: bool, msg: str) -> None:
    global PASS_COUNT
    if not cond:
        raise AssertionError(f"ASSERTION FAILED: {msg}")
    PASS_COUNT += 1


# ============================================================================
# Gate 0: Static Validator, Version 1.2.0 Parity & .pkgmeta Check
# ============================================================================
errs = lua_validator.validate_repo(FS_ROOT)
check(len(errs) == 0, f"lua_validator failed on ForeverSense: {errs}")

toc_txt = (FS_ROOT / "ForeverSense.toc").read_text(encoding="utf-8")
core_txt = (FS_ROOT / "ForeverSenseCore.lua").read_text(encoding="utf-8")
ui_txt = (FS_ROOT / "ForeverSenseUI.lua").read_text(encoding="utf-8")
changelog_txt = (FS_ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
readme_txt = (FS_ROOT / "README.md").read_text(encoding="utf-8")
pkgmeta_txt = (FS_ROOT / ".pkgmeta").read_text(encoding="utf-8")

check(bool(re.search(r"^## Version:\s*1\.2\.0\s*$", toc_txt, re.M)), "ForeverSense.toc must have ## Version: 1.2.0")
check('FS.VERSION = "1.2.0"' in core_txt, 'ForeverSenseCore.lua must set FS.VERSION = "1.2.0"')
check("## 1.2.0 " in changelog_txt, "CHANGELOG.md must document 1.2.0")
check("v1.2.0" in readme_txt, "README.md must reference v1.2.0")
check("COMBAT_LOG_EVENT_UNFILTERED" not in core_txt and "COMBAT_LOG_EVENT_UNFILTERED" not in ui_txt, "Zero COMBAT_LOG_EVENT_UNFILTERED")
check("  - tests" in pkgmeta_txt and "  - tests/*" in pkgmeta_txt, ".pkgmeta must ignore tests and tests/*")
print("[PASS 0] lua_validator.py 0 errors, version 1.2.0 synced, zero CLEU, .pkgmeta ignores tests/")


# ============================================================================
# Strict WoW: Forever (1.60.1 / Interface 16001) Lua Harness
# ============================================================================
LUA_HARNESS = r"""
_G = _G or {}
unpack = unpack or table.unpack
BackdropTemplateMixin = {}
UISpecialFrames = {}
SlashCmdList = {}
FORBIDDEN_LOG = {}
BLOCKED_LOG = {}
CHAT_LOG = {}
SET_TRACKING_LOG = {}
ALL_FRAMES = {}
TIMERS = {}

local FORBIDDEN_EVENTS = {
    ["COMBAT_LOG_EVENT_UNFILTERED"] = true,
    ["COMBAT_LOG_EVENT"] = true,
}

STATE = {
    nowMono = 1000.0,
    playerClassLoc = "Hunter",
    playerClassFile = "HUNTER",
    playerFaction = "Horde",
    inCombat = false,
    playerAffectingCombat = false,
    petAffectingCombat = false,
    isDead = false,
    isResting = false,
    inInstance = false,
    instanceType = "none",
    inGroup = false,
    inRaid = false,
    isAFK = false,
    onTaxi = false,
    isFlying = false,
    castingSpell = "",
    channelingSpell = "",
    feignDeathActive = false,
    inCatForm = false,
    asyncSetTracking = false,
    blockSetTracking = false,
    units = {}, -- [token] = { name, guid, isPlayer, faction, canAttack, isEnemy, dead, inCombat, targetGuid }
    trackers = {
        { name = "Find Minerals",    texture = "Interface\\Icons\\Spell_Nature_Earthquake",          active = false, type = "spell", spellID = 2580  },
        { name = "Find Herbs",       texture = "Interface\\Icons\\INV_Misc_Flower_02",               active = false, type = "spell", spellID = 2383  },
        { name = "Track Beasts",     texture = "Interface\\Icons\\Ability_Tracking",                 active = false, type = "spell", spellID = 1494  },
        { name = "Track Humanoids",  texture = "Interface\\Icons\\Spell_Holy_PrayerOfHealing",       active = false, type = "spell", spellID = 19883 },
        { name = "Track Undead",     texture = "Interface\\Icons\\Spell_Shadow_DarkSummoning",       active = false, type = "spell", spellID = 19884 },
        { name = "Track Hidden",     texture = "Interface\\Icons\\Ability_Stealth",                  active = false, type = "spell", spellID = 19885 },
        { name = "Track Elementals", texture = "Interface\\Icons\\Spell_Frost_SummonWaterElemental", active = false, type = "spell", spellID = 19880 },
        { name = "Track Demons",     texture = "Interface\\Icons\\Spell_Shadow_SummonFelHunter",     active = false, type = "spell", spellID = 19878 },
        { name = "Track Giants",     texture = "Interface\\Icons\\Ability_Racial_Avatar",            active = false, type = "spell", spellID = 19882 },
        { name = "Track Dragonkin",  texture = "Interface\\Icons\\INV_Misc_Head_Dragon_01",          active = false, type = "spell", spellID = 19879 },
        { name = "Mailbox",          texture = "Interface\\Minimap\\Tracking\\Mailbox",              active = true,  type = "town",  spellID = nil   },
    },
    knownSpells = {
        [2580] = true, [2383] = true, [1494] = true, [19883] = true, [19884] = true,
        [19885] = true, [19880] = true, [19878] = true, [19882] = true, [19879] = true,
    },
}

local PLAYER_GUID = "Player-16001-HUNTER01"
local PET_GUID = "Pet-16001-HUNTERPET01"

local function ResolveUnit(u)
    if u == "player" then
        return {
            guid = PLAYER_GUID,
            isPlayer = true,
            faction = STATE.playerFaction,
            canAttack = false,
            isEnemy = false,
            dead = STATE.isDead == true,
            inCombat = (STATE.inCombat == true or STATE.playerAffectingCombat == true),
        }
    elseif u == "pet" then
        return {
            guid = PET_GUID,
            isPlayer = false,
            faction = STATE.playerFaction,
            canAttack = false,
            isEnemy = false,
            dead = false,
            inCombat = (STATE.petAffectingCombat == true or STATE.inCombat == true),
        }
    end
    if type(u) ~= "string" then return nil end
    if STATE.units[u] then return STATE.units[u] end
    if string.sub(u, -6) == "target" then
        local base = string.sub(u, 1, #u - 6)
        local bu = STATE.units[base]
        if bu and bu.targetToken then
            return ResolveUnit(bu.targetToken)
        end
    end
    return nil
end

function issecretvalue(v) return type(v) == "table" and v.__secret == true end
function GetTime() return STATE.nowMono end
function UnitClass(u)
    if u == "player" then return STATE.playerClassLoc, STATE.playerClassFile, 3 end
    local ru = ResolveUnit(u)
    if ru then return ru.classLoc or "Rogue", ru.classFile or "ROGUE", 4 end
    return nil
end
function UnitFactionGroup(u)
    if u == "player" then return STATE.playerFaction, STATE.playerFaction end
    local ru = ResolveUnit(u)
    if ru then return ru.faction, ru.faction end
    return nil
end
function UnitExists(u) return ResolveUnit(u) ~= nil end
function UnitGUID(u) local ru = ResolveUnit(u); return ru and ru.guid or nil end
function UnitIsUnit(a, b)
    local ga, gb = UnitGUID(a), UnitGUID(b)
    return ga ~= nil and ga == gb
end
function UnitIsPlayer(u)
    local ru = ResolveUnit(u)
    return ru ~= nil and ru.isPlayer == true
end
function UnitIsEnemy(a, b)
    if a ~= "player" then return false end
    local rb = ResolveUnit(b)
    if not rb then return false end
    if rb.isEnemy ~= nil then return rb.isEnemy == true end
    if rb.faction and rb.faction ~= STATE.playerFaction then return true end
    return false
end
function UnitCanAttack(a, b)
    if a ~= "player" then return false end
    local rb = ResolveUnit(b)
    if not rb then return false end
    if rb.canAttack ~= nil then return rb.canAttack == true end
    return UnitIsEnemy(a, b)
end
function UnitAffectingCombat(u)
    local ru = ResolveUnit(u)
    return ru ~= nil and ru.inCombat == true
end
function InCombatLockdown() return STATE.inCombat == true end
function UnitIsDeadOrGhost(u)
    local ru = ResolveUnit(u)
    return ru ~= nil and ru.dead == true
end
function IsResting() return STATE.isResting == true end
function IsInInstance() return STATE.inInstance == true, STATE.instanceType or "none" end
function IsInGroup() return STATE.inGroup == true or STATE.inRaid == true end
function IsInRaid() return STATE.inRaid == true end
function UnitIsAFK(u) return u == "player" and STATE.isAFK == true end
function UnitOnTaxi(u) return u == "player" and STATE.onTaxi == true end
function IsFlying() return STATE.isFlying == true end
function UnitCastingInfo(u) return (u == "player" and STATE.castingSpell ~= "") and STATE.castingSpell or nil end
function UnitChannelInfo(u) return (u == "player" and STATE.channelingSpell ~= "") and STATE.channelingSpell or nil end
function IsSpellKnown(spellID) return STATE.knownSpells[tonumber(spellID) or 0] == true end
function IsUsableSpell(spellOrName)
    if spellOrName == 5225 then return STATE.inCatForm == true end
    return true
end
function GetCursorPosition() return 500, 500 end

C_Spell = {
    GetSpellName = function(spellID)
        if spellID == 19883 then return "Track Humanoids" end
        if spellID == 5384 then return "Feign Death" end
        return nil
    end,
}

C_UnitAuras = {
    GetPlayerAuraBySpellID = function(spellID)
        if spellID == 5384 and STATE.feignDeathActive then
            return { name = "Feign Death", spellId = 5384 }
        end
        if spellID == 19883 then
            for _, t in ipairs(STATE.trackers or {}) do
                if t.spellID == 19883 and t.active == true then
                    return { name = "Track Humanoids", spellId = 19883 }
                end
            end
        end
        return nil
    end,
}

C_Minimap = {
    GetNumTrackingTypes = function()
        return #(STATE.trackers or {})
    end,
    GetTrackingInfo = function(idx)
        local t = STATE.trackers and STATE.trackers[idx]
        if not t then return nil end
        return {
            name = t.name,
            texture = t.texture,
            active = t.active == true,
            type = t.type,
            spellID = t.spellID,
        }
    end,
    SetTracking = function(idx, on)
        table.insert(SET_TRACKING_LOG, {
            idx = idx,
            spellID = STATE.trackers[idx] and STATE.trackers[idx].spellID or nil,
            name = STATE.trackers[idx] and STATE.trackers[idx].name or nil,
            on = (on == true),
            at = STATE.nowMono,
            inCombat = STATE.inCombat == true,
            feignDeath = STATE.feignDeathActive == true,
            casting = STATE.castingSpell,
            channeling = STATE.channelingSpell,
        })
        if STATE.blockSetTracking then
            error("ADDON_ACTION_BLOCKED: SetTracking")
        end
        if STATE.asyncSetTracking then
            return
        end
        local target = STATE.trackers and STATE.trackers[idx]
        if not target then return end
        if target.type == "spell" and on == true then
            for i, rec in ipairs(STATE.trackers) do
                if rec.type == "spell" then
                    rec.active = (i == idx)
                end
            end
        else
            target.active = (on == true)
        end
        FireEvent("MINIMAP_UPDATE_TRACKING")
    end,
}

function SetActiveSpellTrackerExternal(spellIDOrNil)
    for _, rec in ipairs(STATE.trackers) do
        if rec.type == "spell" then
            rec.active = (spellIDOrNil ~= nil and rec.spellID == spellIDOrNil)
        end
    end
    FireEvent("MINIMAP_UPDATE_TRACKING")
end

C_Timer = {
    After = function(sec, fn)
        table.insert(TIMERS, { due = STATE.nowMono + (tonumber(sec) or 0), fn = fn, cancelled = false })
    end,
    NewTicker = function(sec, fn)
        local interval = math.max(0.05, tonumber(sec) or 0.25)
        local entry = {
            due = STATE.nowMono + interval,
            interval = interval,
            fn = fn,
            cancelled = false,
            Cancel = function(selfT) selfT.cancelled = true end,
            IsCancelled = function(selfT) return selfT.cancelled == true end,
        }
        table.insert(TIMERS, entry)
        return entry
    end,
}

function AdvanceTime(dt)
    local targetTime = STATE.nowMono + dt
    local guard = 0
    while guard < 2000 do
        guard = guard + 1
        for i = #TIMERS, 1, -1 do
            if TIMERS[i].cancelled then table.remove(TIMERS, i) end
        end
        local nextIdx, bestDue = nil, nil
        for i, t in ipairs(TIMERS) do
            if (not t.cancelled) and t.due <= targetTime + 0.0001 and (not bestDue or t.due < bestDue) then
                bestDue = t.due
                nextIdx = i
            end
        end
        if not nextIdx then break end
        local item = TIMERS[nextIdx]
        STATE.nowMono = item.due
        if item.interval then
            item.due = item.due + item.interval
            item.fn(item)
        else
            table.remove(TIMERS, nextIdx)
            item.fn()
        end
    end
    STATE.nowMono = targetTime
end

local function NewWidget(frameType, name, parent, template)
    local w = {
        _type = frameType,
        _name = name,
        _parent = parent,
        _template = tostring(template or ""),
        _isSecure = string.find(tostring(template or ""), "Secure", 1, true) ~= nil,
        _shown = true,
        _width = 100,
        _height = 24,
        _alpha = 1.0,
        _strata = (parent and parent._strata) or "MEDIUM",
        _level = ((parent and parent._level) or 5) + 1,
        _points = {},
        _scripts = {},
        _events = {},
        _attrs = {},
        _children = {},
        _regions = {},
        _text = "",
        _enabled = true,
        _checked = false,
        _desaturated = false,
    }
    if parent and type(parent._children) == "table" then
        table.insert(parent._children, w)
    end

    local function hasSecureDescendant(node)
        if node._isSecure then return true end
        for _, ch in ipairs(node._children or {}) do
            if hasSecureDescendant(ch) then return true end
        end
        return false
    end

    function w:GetName() return self._name end
    function w:GetObjectType() return self._type end
    function w:GetParent() return self._parent end
    function w:SetParent(p) self._parent = p end
    function w:IsShown() return self._shown == true end
    function w:Show()
        if STATE.inCombat and hasSecureDescendant(self) then
            table.insert(BLOCKED_LOG, "Show() in combat on secure frame: " .. tostring(self._name))
        end
        local wasHidden = not self._shown
        self._shown = true
        if wasHidden and self._scripts["OnShow"] then self._scripts["OnShow"](self) end
    end
    function w:Hide()
        if STATE.inCombat and hasSecureDescendant(self) then
            table.insert(BLOCKED_LOG, "Hide() in combat on secure frame: " .. tostring(self._name))
        end
        local wasShown = self._shown
        self._shown = false
        if wasShown and self._scripts["OnHide"] then self._scripts["OnHide"](self) end
    end
    function w:SetShown(val) if val then self:Show() else self:Hide() end end
    function w:SetSize(width, height) self._explicitWidth = true; self._width = tonumber(width) or self._width; self._height = tonumber(height) or self._height end
    function w:SetWidth(width) self._explicitWidth = true; self._width = tonumber(width) or self._width end
    function w:SetHeight(height) self._height = tonumber(height) or self._height end
    function w:GetWidth() return self._width end
    function w:GetHeight() return self._height end
    function w:GetSize() return self._width, self._height end
    function w:SetFrameStrata(s) self._strata = s end
    function w:GetFrameStrata() return self._strata end
    function w:SetFrameLevel(l)
        if STATE.inCombat and hasSecureDescendant(self) then
            table.insert(BLOCKED_LOG, "SetFrameLevel() in combat on secure frame: " .. tostring(self._name))
        end
        self._level = tonumber(l) or self._level
    end
    function w:GetFrameLevel() return self._level end
    function w:SetToplevel(v) self._toplevel = (v ~= false) end
    function w:SetClampedToScreen() end
    function w:SetMovable() end
    function w:EnableMouse() end
    function w:RegisterForDrag() end
    function w:RegisterForClicks() end
    function w:StartMoving() end
    function w:StopMovingOrSizing() end
    function w:Raise() end
    function w:SetBackdrop(b) self._backdrop = b end
    function w:SetBackdropColor(...) self._bgColor = { ... } end
    function w:SetBackdropBorderColor(...) self._borderColor = { ... } end
    function w:SetAttribute(k, v)
        if STATE.inCombat and self._isSecure then
            table.insert(BLOCKED_LOG, "SetAttribute() in combat on secure frame: " .. tostring(self._name))
        end
        self._attrs[k] = v
    end
    function w:GetAttribute(k) return self._attrs[k] end
    function w:ClearAllPoints() self._points = {} end
    function w:SetPoint(point, relTo, relPoint, x, y)
        if type(relTo) == "number" or relTo == nil then
            y = relPoint; x = relTo; relTo = self._parent or UIParent; relPoint = point
        elseif type(relPoint) == "number" then
            y = x; x = relPoint; relPoint = point
        end
        if type(relTo) == "string" then relTo = _G[relTo] or self._parent or UIParent end
        table.insert(self._points, {
            point = tostring(point or "CENTER"),
            relTo = relTo or self._parent or UIParent,
            relPoint = tostring(relPoint or point or "CENTER"),
            x = tonumber(x) or 0,
            y = tonumber(y) or 0,
        })
    end
    function w:SetAllPoints(relTo)
        relTo = relTo or self._parent or UIParent
        self._points = {
            { point = "TOPLEFT", relTo = relTo, relPoint = "TOPLEFT", x = 0, y = 0 },
            { point = "BOTTOMRIGHT", relTo = relTo, relPoint = "BOTTOMRIGHT", x = 0, y = 0 },
        }
    end
    function w:GetPoint(i)
        local p = self._points[i or 1]
        if not p then return "CENTER", UIParent, "CENTER", 0, 0 end
        return p.point, p.relTo, p.relPoint, p.x, p.y
    end
    function w:GetCenter() return 700, 450 end
    function w:GetEffectiveScale() return 1.0 end
    function w:SetScript(ev, fn) self._scripts[ev] = fn end
    function w:GetScript(ev) return self._scripts[ev] end
    function w:RegisterEvent(ev)
        if FORBIDDEN_EVENTS[ev] then
            table.insert(FORBIDDEN_LOG, "RegisterEvent:" .. tostring(ev))
            error("ADDON_ACTION_FORBIDDEN: " .. tostring(ev))
        end
        self._events[ev] = true
    end
    function w:RegisterUnitEvent(ev, unit1)
        if FORBIDDEN_EVENTS[ev] then
            table.insert(FORBIDDEN_LOG, "RegisterUnitEvent:" .. tostring(ev))
            error("ADDON_ACTION_FORBIDDEN: " .. tostring(ev))
        end
        self._events[ev] = unit1 or true
    end
    function w:UnregisterEvent(ev) self._events[ev] = nil end
    function w:SetText(t)
        self._text = tostring(t or "")
        if self._fs then self._fs._text = self._text end
        if self._type == "FontString" and not self._explicitWidth then
            local plain = (string.gsub((string.gsub(self._text, "|c%x%x%x%x%x%x%x%x", "")), "|r", ""))
            self._width = math.max(8, #plain * 6.5)
        end
    end
    function w:GetText() return self._text or "" end
    function w:SetTextColor() end
    function w:SetJustifyH() end
    function w:SetJustifyV() end
    function w:SetWordWrap() end
    function w:SetNonSpaceWrap() end
    function w:SetMaxLines() end
    function w:SetAlpha(a) self._alpha = tonumber(a) or 1.0 end
    function w:GetAlpha() return self._alpha end
    function w:SetDesaturated(d) self._desaturated = (d == true) end
    function w:SetEnabled(v) self._enabled = (v ~= false) end
    function w:IsEnabled() return self._enabled ~= false end
    function w:SetChecked(v) self._checked = (v == true or v == 1) end
    function w:GetChecked() return self._checked == true end
    function w:Click(mouseBtn)
        local btn = mouseBtn or "LeftButton"
        if self._isSecure and btn == "LeftButton" and not STATE.inCombat then
            local mt = self._attrs["macrotext1"]
            if type(mt) == "string" and string.sub(mt, 1, 6) == "/cast " then
                local spellName = string.gsub(string.sub(mt, 7), "^!", "")
                for idx, rec in ipairs(STATE.trackers) do
                    if rec.type == "spell" and rec.name == spellName then
                        C_Minimap.SetTracking(idx, true)
                        break
                    end
                end
            end
        end
        if self._scripts["OnClick"] then self._scripts["OnClick"](self, btn) end
        if self._scripts["PostClick"] then self._scripts["PostClick"](self, btn) end
    end
    function w:SetTexture(tex) self._texture = tex end
    function w:SetColorTexture(r, g, b, a) self._colorTex = { r, g, b, a } end
    function w:SetVertexColor() end
    function w:SetTexCoord() end
    function w:SetHighlightTexture() end

    if frameType == "GameTooltip" then
        w._lines = {}
        function w:SetOwner() self._lines = {} end
        function w:AddLine(txt) table.insert(self._lines, tostring(txt or "")) end
        function w:Hide() self._shown = false end
    end

    function w:CreateTexture(rName)
        local tex = NewWidget("Texture", rName, self)
        table.insert(self._regions, tex)
        return tex
    end
    function w:CreateFontString(rName)
        local fs = NewWidget("FontString", rName, self)
        fs._height = 14
        table.insert(self._regions, fs)
        return fs
    end
    function w:GetFontString()
        if not self._fs then
            self._fs = self:CreateFontString(nil)
            self._fs._text = self._text or ""
        end
        return self._fs
    end

    -- Strict C++ `rawequal(self, w)` enforcement on EVERY public widget method!
    for k, fn in pairs(w) do
        if type(k) == "string" and string.sub(k, 1, 1) ~= "_" and type(fn) == "function" then
            local origFn = fn
            w[k] = function(selfArg, ...)
                assert(rawequal(selfArg, w),
                    string.format("Dot '.' used instead of colon ':' on C++ widget method %s:%s(...)!", tostring(w._name or w._type), k))
                return origFn(selfArg, ...)
            end
        end
    end

    if name then _G[name] = w end
    table.insert(ALL_FRAMES, w)
    return w
end

UIParent = NewWidget("Frame", "UIParent", nil)
UIParent:SetSize(1600, 900)
UIParent._points = { { point = "TOPLEFT", relTo = nil, relPoint = "TOPLEFT", x = 0, y = 0 } }
Minimap = NewWidget("Frame", "Minimap", UIParent)
Minimap:SetSize(140, 140)
GameTooltip = NewWidget("GameTooltip", "GameTooltip", UIParent)
DEFAULT_CHAT_FRAME = { AddMessage = function(_, msg) table.insert(CHAT_LOG, msg) end }
Settings = {
    RegisterCanvasLayoutCategory = function(panel, title) return { panel = panel, title = title } end,
    RegisterAddOnCategory = function() end,
}

function CreateFrame(frameType, name, parent, template)
    return NewWidget(frameType, name, parent or UIParent, template)
end

function FireEvent(ev, ...)
    for _, f in ipairs(ALL_FRAMES) do
        if f._events and f._events[ev] and type(f._scripts["OnEvent"]) == "function" then
            f._scripts["OnEvent"](f, ev, ...)
        end
    end
end

function ResolveFrameRects(rootFrame)
    local cache = {}
    local visiting = {}

    local function anchorCoord(rect, pt)
        local l, t, r, b = rect.left, rect.top, rect.right, rect.bottom
        local cx, cy = (l + r) * 0.5, (t + b) * 0.5
        if pt == "TOPLEFT" then return l, t
        elseif pt == "TOP" then return cx, t
        elseif pt == "TOPRIGHT" then return r, t
        elseif pt == "LEFT" then return l, cy
        elseif pt == "CENTER" then return cx, cy
        elseif pt == "RIGHT" then return r, cy
        elseif pt == "BOTTOMLEFT" then return l, b
        elseif pt == "BOTTOM" then return cx, b
        elseif pt == "BOTTOMRIGHT" then return r, b
        end
        return cx, cy
    end

    local function solve(w)
        if w == nil or w == UIParent then
            return { left = 0, top = 0, right = 1600, bottom = 900 }
        end
        if cache[w] then return cache[w] end
        if visiting[w] then
            return { left = 0, top = 0, right = w._width or 100, bottom = w._height or 24 }
        end
        visiting[w] = true

        local width = tonumber(w._width) or 100
        local height = tonumber(w._height) or 24
        local pts = w._points or {}
        local left, top, right, bottom = nil, nil, nil, nil

        for _, p in ipairs(pts) do
            local refRect = solve(p.relTo or w._parent or UIParent)
            local rx, ry = anchorCoord(refRect, p.relPoint)
            local ax = rx + (tonumber(p.x) or 0)
            local ay = ry - (tonumber(p.y) or 0)
            local pt = p.point
            if string.find(pt, "LEFT", 1, true) then left = ax
            elseif string.find(pt, "RIGHT", 1, true) then right = ax
            else left = ax - width * 0.5; right = ax + width * 0.5 end

            if string.find(pt, "TOP", 1, true) then top = ay
            elseif string.find(pt, "BOTTOM", 1, true) then bottom = ay
            else top = ay - height * 0.5; bottom = ay + height * 0.5 end
        end

        if left and not right then right = left + width end
        if right and not left then left = right - width end
        if top and not bottom then bottom = top + height end
        if bottom and not top then top = bottom - height end
        if not left then left, right = 400, 400 + width end
        if not top then top, bottom = 200, 200 + height end

        local res = { left = left, top = top, right = right, bottom = bottom }
        cache[w] = res
        visiting[w] = nil
        return res
    end

    local overlaps = {}
    local function inspectParent(p)
        local interactive = {}
        for _, ch in ipairs(p._children or {}) do
            if ch._shown and (ch._type == "Button" or ch._type == "CheckButton" or ch._type == "EditBox" or ch._type == "Slider") then
                table.insert(interactive, ch)
            end
            if ch._shown then inspectParent(ch) end
        end
        for i = 1, #interactive do
            for j = i + 1, #interactive do
                local a, b = interactive[i], interactive[j]
                local ra, rb = solve(a), solve(b)
                local ix = math.min(ra.right, rb.right) - math.max(ra.left, rb.left)
                local iy = math.min(ra.bottom, rb.bottom) - math.max(ra.top, rb.top)
                if ix > 0.5 and iy > 0.5 then
                    table.insert(overlaps, string.format("WIDGET %s <-> %s (%.1fx%.1f)",
                        tostring(a._name or a._text or a._type), tostring(b._name or b._text or b._type), ix, iy))
                end
            end
        end

        local texts = {}
        for _, rg in ipairs(p._regions or {}) do
            if rg._shown and rg._type == "FontString" and (rg._text or "") ~= "" then
                table.insert(texts, rg)
            end
        end
        for i = 1, #texts do
            for j = i + 1, #texts do
                local a, b = texts[i], texts[j]
                local ra, rb = solve(a), solve(b)
                local ix = math.min(ra.right, rb.right) - math.max(ra.left, rb.left)
                local iy = math.min(ra.bottom, rb.bottom) - math.max(ra.top, rb.top)
                if ix > 0.5 and iy > 0.5 then
                    table.insert(overlaps, string.format("TEXT '%s' <-> '%s' (%.1fx%.1f)",
                        tostring(a._text), tostring(b._text), ix, iy))
                end
            end
        end
    end

    solve(rootFrame)
    inspectParent(rootFrame)
    return overlaps
end
"""

lua = LuaRuntime(unpack_returned_tuples=True)
lua.execute(LUA_HARNESS)

# Hunter starts with ONLY Find Minerals + Find Herbs checked in normal PvE rotation (Track Humanoids UNCHECKED!)
lua.execute("""
_G.ForeverSenseDB = { settings = { guideSeen = true } }
_G.ForeverSenseCharDB = {
    defaultsInitialized = true,
    selectedTrackers = {
        ["id:2580"] = true, -- Find Minerals
        ["id:2383"] = true, -- Find Herbs
    },
}
""")

ns_tbl = lua.table()
load_fn = lua.eval("load or loadstring")
for raw in toc_txt.splitlines():
    line = raw.strip()
    if not line or line.startswith("#"):
        continue
    fpath = FS_ROOT / line
    check(fpath.exists(), f"TOC file missing: {fpath}")
    chunk = load_fn(fpath.read_text(encoding="utf-8"), f"@{fpath.name}")
    chunk("ForeverSense", ns_tbl)

lua.execute("""
FireEvent("PLAYER_LOGIN")
FireEvent("PLAYER_ENTERING_WORLD")
""")
fs = lua.eval("_G.ForeverSense")
check(lua.eval("_G.ForeverSense:GetSettings().hunterPvPHumanoids") is True, "hunterPvPHumanoids must default to true")
check(lua.eval("_G.ForeverSense:IsPlayerHunter()") is True, "IsPlayerHunter() must return true for HUNTER")
check(len(lua.eval("FORBIDDEN_LOG")) == 0, "0 forbidden events registered")
print("[PASS 0B] Hunter runtime initialized with hunterPvPHumanoids=true default & strict rawequal wrapper")


# ============================================================================
# Scenario 1: Battleground ("pvp") & Arena ("arena") Combat Auto-Track Humanoids
# ============================================================================
lua.execute("""
-- Zone into Warsong Gulch with Find Herbs active out of combat
SetActiveSpellTrackerExternal(2383)
SET_TRACKING_LOG = {}
STATE.inInstance = true
STATE.instanceType = "pvp"
FireEvent("PLAYER_ENTERING_WORLD")
""")
# Out of combat in WSG: pre-arms /cast !Track Humanoids without spamming SetTracking out of combat
macro_prearm = lua.eval("_G.ForeverSenseSwapBtn:GetAttribute('macrotext1')")
check(macro_prearm == "/cast !Track Humanoids", f"Scenario 1: Expected BG pre-arm '/cast !Track Humanoids', got {macro_prearm!r}")
check(len(macro_prearm.encode("utf-8")) <= 255, "Scenario 1: Secure macro must be <= 255 bytes")
check(lua.eval("#SET_TRACKING_LOG") == 0, "Scenario 1: Must not spam SetTracking while standing out of combat in BG start room")

# Combat starts in WSG with Find Herbs active -> immediately switches to Track Humanoids (19883, idx=4)
lua.execute("""
STATE.inCombat = true
STATE.playerAffectingCombat = true
FireEvent("PLAYER_REGEN_DISABLED")
""")
check(lua.eval("#SET_TRACKING_LOG") == 1, f"Scenario 1: Expected 1 SetTracking call on BG combat start, got {lua.eval('#SET_TRACKING_LOG')}")
check(lua.eval("SET_TRACKING_LOG[1].spellID") == 19883, "Scenario 1: Must activate Track Humanoids (19883)")
check(fs.activeKey == "id:19883" and fs._pvpHumanoidsLockActive is True, "Scenario 1: Track Humanoids active & locked")
check("PvP: Track Humanoids" in lua.eval("_G.ForeverSensePillFrame.line2:GetText()"), "Scenario 1: Pill shows PvP: Track Humanoids")

# Advance 15 seconds mid-BG-fight -> 0 cycling away from Track Humanoids!
lua.execute("AdvanceTime(15.0)")
check(lua.eval("#SET_TRACKING_LOG") == 1 and fs.activeKey == "id:19883", "Scenario 1: Must hold Track Humanoids throughout BG combat (0 cycling away)")

# End combat, then start NEXT BG fight while Track Humanoids is ALREADY active -> 0 extra SetTracking calls!
lua.execute("""
STATE.inCombat = false
STATE.playerAffectingCombat = false
FireEvent("PLAYER_REGEN_ENABLED")
-- Inside BG (pauseInInstance=true), Track Humanoids stays active between skirmishes
assert(_G.ForeverSense.activeKey == "id:19883", "Track Humanoids stays on inside BG between skirmishes")
SET_TRACKING_LOG = {}
STATE.inCombat = true
STATE.playerAffectingCombat = true
FireEvent("PLAYER_REGEN_DISABLED")
AdvanceTime(5.0)
""")
check(lua.eval("#SET_TRACKING_LOG") == 0, "Scenario 1B: Must make 0 SetTracking calls when Track Humanoids is ALREADY active (0 wasted GCD!)")
check(fs._pvpHumanoidsLockActive is True and fs.activeKey == "id:19883", "Scenario 1B: Locked active without recasting")

# Also test BG combat start from Track Beasts (1494) and from nil (no tracking active), plus Arena ("arena")
lua.execute("""
STATE.inCombat = false; STATE.playerAffectingCombat = false
FireEvent("PLAYER_REGEN_ENABLED")
SetActiveSpellTrackerExternal(1494) -- Track Beasts
SET_TRACKING_LOG = {}
STATE.inCombat = true; STATE.playerAffectingCombat = true
FireEvent("PLAYER_REGEN_DISABLED")
assert(#SET_TRACKING_LOG == 1 and SET_TRACKING_LOG[1].spellID == 19883, "Switched from Track Beasts -> Track Humanoids in BG")

STATE.inCombat = false; STATE.playerAffectingCombat = false
FireEvent("PLAYER_REGEN_ENABLED")
SetActiveSpellTrackerExternal(nil) -- No tracker active
STATE.instanceType = "arena"
SET_TRACKING_LOG = {}
FireEvent("START_AUTOREPEAT_SPELL")
STATE.inCombat = true; STATE.playerAffectingCombat = true
FireEvent("PLAYER_REGEN_DISABLED")
""")
check(lua.eval("#SET_TRACKING_LOG") == 1 and lua.eval("SET_TRACKING_LOG[1].spellID") == 19883, "Scenario 1C: Arena combat from nil activates Track Humanoids exactly once")
lua.execute("""
STATE.inCombat = false; STATE.playerAffectingCombat = false
STATE.inInstance = false; STATE.instanceType = "none"
FireEvent("PLAYER_REGEN_ENABLED")
FireEvent("PLAYER_ENTERING_WORLD")
""")
print("[PASS 1] Scenario 1: BG & Arena combat activation (from Herbs/Beasts/nil), 15s combat hold & 0-GCD already-active protection")


# ============================================================================
# Scenario 2: World PvP Outgoing Attack (Horde + Alliance Parity, Unchecked Strip, Paused & Duel!)
# ============================================================================
# 2A: Horde Hunter initiates Auto Shot (START_AUTOREPEAT_SPELL) on enemy Alliance player while Track Humanoids is UNCHECKED & ForeverSense is PAUSED!
lua.execute("""
AdvanceTime(1.0)
SetActiveSpellTrackerExternal(2580) -- Find Minerals active
_G.ForeverSense.userPaused = true   -- User even paused normal PvE cycling!
SET_TRACKING_LOG = {}
STATE.playerFaction = "Horde"
STATE.units = {
    target = {
        guid = "Player-16001-ALLY01",
        name = "Nightelfrogue",
        isPlayer = true,
        faction = "Alliance",
        canAttack = true,
        isEnemy = true,
        dead = false,
        inCombat = false,
    },
}
FireEvent("PLAYER_TARGET_CHANGED")
""")
# Pre-lockdown target change on hostile player pre-arms ForeverSenseSwapBtn to /cast !Track Humanoids!
check(lua.eval("_G.ForeverSenseSwapBtn:GetAttribute('macrotext1')") == "/cast !Track Humanoids", "Scenario 2A: Targeting enemy player pre-arms /cast !Track Humanoids")

lua.execute("""
-- Auto Shot initiated BEFORE InCombatLockdown() becomes true!
FireEvent("START_AUTOREPEAT_SPELL")
assert(#SET_TRACKING_LOG == 1 and SET_TRACKING_LOG[1].spellID == 19883 and SET_TRACKING_LOG[1].inCombat == false,
    "Must activate Track Humanoids pre-lockdown on START_AUTOREPEAT_SPELL!")
-- 0.05s later InCombatLockdown() engages -> 0 duplicate SetTracking calls!
AdvanceTime(0.05)
STATE.inCombat = true; STATE.playerAffectingCombat = true
FireEvent("PLAYER_REGEN_DISABLED")
""")
check(lua.eval("#SET_TRACKING_LOG") == 1, "Scenario 2A: 0 duplicate SetTracking calls when PLAYER_REGEN_DISABLED follows START_AUTOREPEAT_SPELL")
check(fs.activeKey == "id:19883", "Scenario 2A: Horde Hunter has Track Humanoids active")

# 2B: Alliance Hunter initiates right-click attack (PLAYER_ENTER_COMBAT) on enemy Horde player (100% Faction Parity!)
lua.execute("""
STATE.inCombat = false; STATE.playerAffectingCombat = false
_G.ForeverSense.userPaused = false
FireEvent("PLAYER_REGEN_ENABLED")
AdvanceTime(1.0)
SetActiveSpellTrackerExternal(2383) -- Find Herbs active
SET_TRACKING_LOG = {}
STATE.playerFaction = "Alliance"
STATE.units = {
    target = {
        guid = "Player-16001-HORDE01",
        name = "Orcwarrior",
        isPlayer = true,
        faction = "Horde",
        canAttack = true,
        isEnemy = true,
        dead = false,
        inCombat = false,
    },
}
FireEvent("PLAYER_ENTER_COMBAT")
STATE.inCombat = true; STATE.playerAffectingCombat = true
FireEvent("PLAYER_REGEN_DISABLED")
""")
check(lua.eval("#SET_TRACKING_LOG") == 1 and lua.eval("SET_TRACKING_LOG[1].spellID") == 19883, "Scenario 2B: Alliance Hunter vs Horde player parity verified")

# 2C: Same-faction Duel outside rested city (DUEL_INBOUNDS -> combat start -> DUEL_FINISHED)
lua.execute("""
STATE.inCombat = false; STATE.playerAffectingCombat = false
STATE.units = {}
FireEvent("PLAYER_REGEN_ENABLED")
AdvanceTime(1.0)
STATE.isResting = true -- Rested right outside city gates (pauseInCity = true)
SetActiveSpellTrackerExternal(1494) -- Track Beasts
SET_TRACKING_LOG = {}
FireEvent("DUEL_INBOUNDS")
STATE.inCombat = true; STATE.playerAffectingCombat = true
FireEvent("PLAYER_REGEN_DISABLED")
""")
check(lua.eval("#SET_TRACKING_LOG") == 1 and lua.eval("SET_TRACKING_LOG[1].spellID") == 19883, "Scenario 2C: Active Duel activates Track Humanoids even while rested near city")
lua.execute("""
STATE.isResting = false
STATE.inCombat = false; STATE.playerAffectingCombat = false
FireEvent("DUEL_FINISHED")
FireEvent("PLAYER_REGEN_ENABLED")
""")
print("[PASS 2] Scenario 2: World PvP outgoing attacks (Horde + Alliance parity, unchecked strip, userPaused) & Active Duels verified")


# ============================================================================
# Scenario 3: Ambushed Multi-Target World PvP vs Pure PvE Wolf Protection
# ============================================================================
lua.execute("""
AdvanceTime(1.0)
STATE.playerFaction = "Horde"
SetActiveSpellTrackerExternal(2383) -- Find Herbs active
SET_TRACKING_LOG = {}

-- 3A: PvP-flagged Hunter shoots a plain PvE Wolf while an out-of-combat Alliance player rides past on nameplate5!
STATE.units = {
    target = {
        guid = "Creature-16001-WOLF01",
        name = "Timber Wolf",
        isPlayer = false,
        canAttack = true,
        isEnemy = true,
        dead = false,
        inCombat = true,
    },
    nameplate5 = {
        guid = "Player-16001-PASSERBY",
        name = "Paladinpasserby",
        isPlayer = true,
        faction = "Alliance",
        canAttack = true,
        isEnemy = true,
        dead = false,
        inCombat = false, -- NOT in combat and NOT targeting player/pet!
    },
}
FireEvent("START_AUTOREPEAT_SPELL")
STATE.inCombat = true; STATE.playerAffectingCombat = true
FireEvent("PLAYER_REGEN_DISABLED")
""")
check(lua.eval("#SET_TRACKING_LOG") == 0, "Scenario 3A: Plain PvE wolf fight MUST NOT switch to Track Humanoids (even with peaceful enemy player nearby)")
check(fs.activeKey == "id:2383", "Scenario 3A: Find Herbs remains undisturbed during pure PvE wolf fight")

# 3B: Now an enemy Rogue ambushes from stealth on nameplate3 (in combat & targeting player) with NO Hunter target selected!
lua.execute("""
STATE.inCombat = false; STATE.playerAffectingCombat = false
STATE.units = {}
FireEvent("PLAYER_REGEN_ENABLED")
AdvanceTime(1.0)
SetActiveSpellTrackerExternal(2383)
SET_TRACKING_LOG = {}

STATE.units = {
    nameplate3 = {
        guid = "Player-16001-AMBUSHROGUE",
        name = "Gankrogue",
        isPlayer = true,
        faction = "Alliance",
        canAttack = true,
        isEnemy = true,
        dead = false,
        inCombat = true,
        targetToken = "player",
    },
}
STATE.inCombat = true; STATE.playerAffectingCombat = true
FireEvent("PLAYER_REGEN_DISABLED")
""")
check(lua.eval("#SET_TRACKING_LOG") == 1 and lua.eval("SET_TRACKING_LOG[1].spellID") == 19883, "Scenario 3B: Ambushed Hunter detects enemy player on nameplate3 and activates Track Humanoids")

# 3C: Off-screen sniper enters combat at t=0 (no nameplate yet), then steps onto nameplate7 at t=0.2s (NAME_PLATE_UNIT_ADDED)
lua.execute("""
STATE.inCombat = false; STATE.playerAffectingCombat = false
STATE.units = {}
FireEvent("PLAYER_REGEN_ENABLED")
AdvanceTime(1.0)
SetActiveSpellTrackerExternal(1494) -- Track Beasts
SET_TRACKING_LOG = {}

STATE.inCombat = true; STATE.playerAffectingCombat = true
FireEvent("PLAYER_REGEN_DISABLED")
assert(#SET_TRACKING_LOG == 0, "At t=0 sniper is 41yd off-screen: not yet confirmed PvP")
AdvanceTime(0.20)
STATE.units.nameplate7 = {
    guid = "Player-16001-SNIPER",
    name = "Dwarfhunter",
    isPlayer = true,
    faction = "Alliance",
    canAttack = true,
    isEnemy = true,
    dead = false,
    inCombat = true,
    targetToken = "player",
}
FireEvent("NAME_PLATE_UNIT_ADDED", "nameplate7")
""")
check(lua.eval("#SET_TRACKING_LOG") == 1 and lua.eval("SET_TRACKING_LOG[1].spellID") == 19883, "Scenario 3C: Delayed 0.2s NAME_PLATE_UNIT_ADDED immediately activates Track Humanoids")
lua.execute("""
STATE.inCombat = false; STATE.playerAffectingCombat = false
STATE.units = {}
FireEvent("PLAYER_REGEN_ENABLED")
""")
print("[PASS 3] Scenario 3: Ambushed nameplate/off-screen World PvP detection & 100% pure PvE wolf protection verified")


# ============================================================================
# Scenario 4: Hard-Casting Aimed Shot & Channeling Volley Deferral
# ============================================================================
lua.execute("""
AdvanceTime(1.0)
SetActiveSpellTrackerExternal(1494) -- Track Beasts
SET_TRACKING_LOG = {}
STATE.castingSpell = "Aimed Shot"
STATE.units = {
    target = {
        guid = "Player-16001-MAGE01",
        name = "Gnomemage",
        isPlayer = true,
        faction = "Alliance",
        canAttack = true,
        isEnemy = true,
        dead = false,
        inCombat = true,
    },
}
STATE.inCombat = true; STATE.playerAffectingCombat = true
FireEvent("UNIT_SPELLCAST_START", "player")
FireEvent("PLAYER_REGEN_DISABLED")
""")
check(lua.eval("#SET_TRACKING_LOG") == 0, "Scenario 4A: MUST NOT call SetTracking while hard-casting Aimed Shot!")
check(fs._pendingPvPHumanoids is True, "Scenario 4A: _pendingPvPHumanoids queued while casting Aimed Shot")
check("PvP: Queued" in lua.eval("_G.ForeverSensePillFrame.line2:GetText()"), "Scenario 4A: Pill displays PvP: Queued (Casting)")

lua.execute("""
AdvanceTime(1.5)
STATE.castingSpell = ""
FireEvent("UNIT_SPELLCAST_STOP", "player")
""")
check(lua.eval("#SET_TRACKING_LOG") == 1 and lua.eval("SET_TRACKING_LOG[1].spellID") == 19883, "Scenario 4A: Immediately activates Track Humanoids on UNIT_SPELLCAST_STOP after Aimed Shot")
check(fs._pendingPvPHumanoids is False and fs._pvpHumanoidsLockActive is True, "Scenario 4A: Lock active after Aimed Shot completes")

# 4B: Channeling Volley deferral -> activates on UNIT_SPELLCAST_CHANNEL_STOP
lua.execute("""
STATE.inCombat = false; STATE.playerAffectingCombat = false
FireEvent("PLAYER_REGEN_ENABLED")
AdvanceTime(1.0)
SetActiveSpellTrackerExternal(1494)
SET_TRACKING_LOG = {}
STATE.channelingSpell = "Volley"
STATE.inCombat = true; STATE.playerAffectingCombat = true
FireEvent("UNIT_SPELLCAST_CHANNEL_START", "player")
FireEvent("PLAYER_REGEN_DISABLED")
assert(#SET_TRACKING_LOG == 0 and _G.ForeverSense._pendingPvPHumanoids == true, "Deferred during Volley channel")
STATE.channelingSpell = ""
FireEvent("UNIT_SPELLCAST_CHANNEL_STOP", "player")
""")
check(lua.eval("#SET_TRACKING_LOG") == 1 and lua.eval("SET_TRACKING_LOG[1].spellID") == 19883, "Scenario 4B: Immediately activates Track Humanoids on UNIT_SPELLCAST_CHANNEL_STOP")
lua.execute("""
STATE.inCombat = false; STATE.playerAffectingCombat = false
STATE.units = {}
FireEvent("PLAYER_REGEN_ENABLED")
""")
print("[PASS 4] Scenario 4: Aimed Shot hard-cast & Volley channel protection + instant post-cast activation verified")


# ============================================================================
# Scenario 5: Feign Death (spellID = 5384) Protection (In-Combat AND Post-Combat Trap Combo!)
# ============================================================================
# 5A: Feign Death active during PvP combat -> NEVER calls SetTracking while Feigning!
lua.execute("""
AdvanceTime(1.0)
SetActiveSpellTrackerExternal(1494)
SET_TRACKING_LOG = {}
STATE.feignDeathActive = true
STATE.units = {
    target = {
        guid = "Player-16001-WARLOCK01",
        name = "Humanwarlock",
        isPlayer = true,
        faction = "Alliance",
        canAttack = true,
        isEnemy = true,
        dead = false,
        inCombat = true,
    },
}
STATE.inCombat = true; STATE.playerAffectingCombat = true
FireEvent("PLAYER_REGEN_DISABLED")
AdvanceTime(2.0)
""")
check(lua.eval("#SET_TRACKING_LOG") == 0, "Scenario 5A: MUST NEVER call SetTracking while Feign Death (5384) is active in PvP combat!")

# Hunter stands up from Feign Death while STILL in PvP combat -> UNIT_AURA activates Track Humanoids!
lua.execute("""
STATE.feignDeathActive = false
FireEvent("UNIT_AURA", "player")
""")
check(lua.eval("#SET_TRACKING_LOG") == 1 and lua.eval("SET_TRACKING_LOG[1].spellID") == 19883, "Scenario 5A: Standing up from Feign Death mid-PvP combat activates Track Humanoids cleanly")

# 5B: Classic Hunter Feign Death -> Freezing Trap drop-combat combo while Single-Locked to Find Herbs (2383)!
lua.execute("""
STATE.inCombat = false; STATE.playerAffectingCombat = false
STATE.units = {}
FireEvent("PLAYER_REGEN_ENABLED")
AdvanceTime(1.0)

-- Lock ForeverSense to ONLY Find Herbs (Single-Tracker Lock, ERR-112)
_G.ForeverSense:ToggleTrackerEnabled("id:2580", true) -- uncheck Find Minerals -> only Find Herbs (id:2383) enabled!
assert(_G.ForeverSense.activeKey == "id:2383" and _G.ForeverSense.pauseReason == "SINGLE_LOCK", "Locked on Find Herbs")

-- Enemy Warrior jumps Hunter -> switches to Track Humanoids
STATE.units = {
    target = {
        guid = "Player-16001-WARR01",
        name = "Dwarfwarrior",
        isPlayer = true,
        faction = "Alliance",
        canAttack = true,
        isEnemy = true,
        dead = false,
        inCombat = true,
    },
}
SET_TRACKING_LOG = {}
STATE.inCombat = true; STATE.playerAffectingCombat = true
FireEvent("PLAYER_REGEN_DISABLED")
assert(#SET_TRACKING_LOG == 1 and _G.ForeverSense.activeKey == "id:19883", "Switched to Track Humanoids in PvP")

-- Mid-fight Hunter casts Feign Death (5384), which drops combat (PLAYER_REGEN_ENABLED while still lying in Feign Death!)
SET_TRACKING_LOG = {}
STATE.feignDeathActive = true
STATE.inCombat = false; STATE.playerAffectingCombat = false
STATE.units = {}
FireEvent("PLAYER_REGEN_ENABLED")
AdvanceTime(1.0)
""")
check(lua.eval("#SET_TRACKING_LOG") == 0, "Scenario 5B: PLAYER_REGEN_ENABLED during Feign Death MUST NOT call SetTracking (would break Feign Death!)")

# Hunter stands up out of combat (Feign Death aura fades) -> Find Herbs Single-Lock restores immediately!
lua.execute("""
STATE.feignDeathActive = false
FireEvent("UNIT_AURA", "player")
""")
check(lua.eval("#SET_TRACKING_LOG") == 1 and lua.eval("SET_TRACKING_LOG[1].spellID") == 2383, "Scenario 5B: Once Feign Death ends out of combat, Single-Locked Find Herbs restores cleanly!")
check(fs.activeKey == "id:2383" and fs.pauseReason == "SINGLE_LOCK", "Scenario 5B: Back in SINGLE_LOCK on Find Herbs")
print("[PASS 5] Scenario 5: Feign Death (5384) protection verified for both mid-combat & post-combat PLAYER_REGEN_ENABLED")


# ============================================================================
# Scenario 6: Post-Combat Restore (Single-Lock + N-Way Cycling), Non-Hunter Druid Isolation,
#             /fs pvp Toggle, Blocked Pill Alert, <= 255B Macro & Dual-Theme 0-Overlap Audit
# ============================================================================
# 6A: Single-Lock normal post-combat restore (no Feign Death)
lua.execute("""
AdvanceTime(1.0)
SET_TRACKING_LOG = {}
STATE.units = {
    target = { guid = "Player-16001-ROGUE2", name = "Humanrogue", isPlayer = true, faction = "Alliance", canAttack = true, isEnemy = true, dead = false, inCombat = true },
}
STATE.inCombat = true; STATE.playerAffectingCombat = true
FireEvent("PLAYER_REGEN_DISABLED")
assert(#SET_TRACKING_LOG == 1 and _G.ForeverSense.activeKey == "id:19883", "PvP Humanoids active")
AdvanceTime(4.0)
assert(#SET_TRACKING_LOG == 1, "Single-Lock did not overwrite Track Humanoids mid-PvP fight")

STATE.inCombat = false; STATE.playerAffectingCombat = false
STATE.units = {}
FireEvent("PLAYER_REGEN_ENABLED")
""")
check(lua.eval("#SET_TRACKING_LOG") == 2 and lua.eval("SET_TRACKING_LOG[2].spellID") == 2383, "Scenario 6A: Single-Lock immediately restores Find Herbs on PLAYER_REGEN_ENABLED")

# 6B: 2-Tracker Auto-Cycle (Minerals + Herbs, Track Humanoids UNCHECKED) -> restores Minerals & resumes cycling without false Yielding!
lua.execute("""
AdvanceTime(1.0)
_G.ForeverSense:ToggleTrackerEnabled("id:2580", true) -- Minerals + Herbs enabled
SetActiveSpellTrackerExternal(2580) -- Find Minerals active before fight
SET_TRACKING_LOG = {}
STATE.units = {
    target = { guid = "Player-16001-ROGUE3", name = "Elfrogue", isPlayer = true, faction = "Alliance", canAttack = true, isEnemy = true, dead = false, inCombat = true },
}
STATE.inCombat = true; STATE.playerAffectingCombat = true
FireEvent("PLAYER_REGEN_DISABLED")
assert(#SET_TRACKING_LOG == 1 and _G.ForeverSense.activeKey == "id:19883", "Switched to Track Humanoids")

STATE.inCombat = false; STATE.playerAffectingCombat = false
STATE.units = {}
FireEvent("PLAYER_REGEN_ENABLED")
""")
check(fs.activeKey == "id:2580" and fs.unselectedActiveName is None, f"Scenario 6B: Restored pre-PvP Find Minerals with zero false Yielding (activeKey={fs.activeKey})")
lua.execute("AdvanceTime(3.5)")
check(fs.activeKey == "id:2383", "Scenario 6B: N-Way Auto-Cycle resumed rotating Minerals -> Herbs after PvP combat")

# 6C: Slash /fs pvp off & /fs pvp on + Settings Checkbox
lua.execute("""
SlashCmdList["FOREVERSENSE"]("pvp off")
assert(_G.ForeverSense:GetSettings().hunterPvPHumanoids == false, "/fs pvp off disables setting")
SET_TRACKING_LOG = {}
STATE.inInstance = true; STATE.instanceType = "pvp"
STATE.inCombat = true; STATE.playerAffectingCombat = true
FireEvent("PLAYER_REGEN_DISABLED")
assert(#SET_TRACKING_LOG == 0, "Disabled hunterPvPHumanoids must not auto-cast")
STATE.inCombat = false; STATE.playerAffectingCombat = false
STATE.inInstance = false; STATE.instanceType = "none"
FireEvent("PLAYER_REGEN_ENABLED")
SlashCmdList["FOREVERSENSE"]("hunterpvp on")
assert(_G.ForeverSense:GetSettings().hunterPvPHumanoids == true, "/fs hunterpvp on re-enables setting")
""")
check(lua.eval("_G.ForeverSense:GetSettings().hunterPvPHumanoids") is True, "Scenario 6C: /fs pvp off & /fs hunterpvp on verified")

# 6D: Non-Hunter Class Isolation (Druid Cat Form Track Humanoids 5225 unaffected by Hunter PvP rule!)
lua.execute(r"""
STATE.playerClassLoc = "Druid"
STATE.playerClassFile = "DRUID"
STATE.inCatForm = false
STATE.trackers = {
    { name = "Find Herbs",      texture = "Interface\\Icons\\INV_Misc_Flower_02", active = true,  type = "spell", spellID = 2383 },
    { name = "Track Humanoids", texture = "Interface\\Icons\\Ability_Tracking",   active = false, type = "spell", spellID = 5225 },
}
STATE.knownSpells = { [2383] = true, [5225] = true }
FireEvent("SPELLS_CHANGED")
SET_TRACKING_LOG = {}
STATE.inInstance = true; STATE.instanceType = "pvp"
STATE.inCombat = true; STATE.playerAffectingCombat = true
FireEvent("PLAYER_REGEN_DISABLED")
""")
check(lua.eval("_G.ForeverSense:IsPlayerHunter()") is False and lua.eval("#SET_TRACKING_LOG") == 0, "Scenario 6D: Druid (non-Hunter) is 100% isolated from Hunter PvP rule")

# Restore Hunter state & test ADDON_ACTION_BLOCKED combat fallback gold pill alert ("PvP! Track Humanoids")
lua.execute(r"""
STATE.inCombat = false; STATE.playerAffectingCombat = false
STATE.inInstance = false; STATE.instanceType = "none"
STATE.playerClassLoc = "Hunter"; STATE.playerClassFile = "HUNTER"
STATE.trackers = {
    { name = "Find Minerals",    texture = "Interface\\Icons\\Spell_Nature_Earthquake",          active = false, type = "spell", spellID = 2580  },
    { name = "Find Herbs",       texture = "Interface\\Icons\\INV_Misc_Flower_02",               active = true,  type = "spell", spellID = 2383  },
    { name = "Track Beasts",     texture = "Interface\\Icons\\Ability_Tracking",                 active = false, type = "spell", spellID = 1494  },
    { name = "Track Humanoids",  texture = "Interface\\Icons\\Spell_Holy_PrayerOfHealing",       active = false, type = "spell", spellID = 19883 },
    { name = "Track Undead",     texture = "Interface\\Icons\\Spell_Shadow_DarkSummoning",       active = false, type = "spell", spellID = 19884 },
    { name = "Track Hidden",     texture = "Interface\\Icons\\Ability_Stealth",                  active = false, type = "spell", spellID = 19885 },
    { name = "Track Elementals", texture = "Interface\\Icons\\Spell_Frost_SummonWaterElemental", active = false, type = "spell", spellID = 19880 },
    { name = "Track Demons",     texture = "Interface\\Icons\\Spell_Shadow_SummonFelHunter",     active = false, type = "spell", spellID = 19878 },
    { name = "Track Giants",     texture = "Interface\\Icons\\Ability_Racial_Avatar",            active = false, type = "spell", spellID = 19882 },
    { name = "Track Dragonkin",  texture = "Interface\\Icons\\INV_Misc_Head_Dragon_01",          active = false, type = "spell", spellID = 19879 },
}
STATE.knownSpells = {
    [2580] = true, [2383] = true, [1494] = true, [19883] = true, [19884] = true,
    [19885] = true, [19880] = true, [19878] = true, [19882] = true, [19879] = true,
}
FireEvent("PLAYER_REGEN_ENABLED")
FireEvent("SPELLS_CHANGED")
AdvanceTime(1.0)

STATE.blockSetTracking = true
STATE.inInstance = true; STATE.instanceType = "pvp"
STATE.inCombat = true; STATE.playerAffectingCombat = true
FireEvent("PLAYER_REGEN_DISABLED")
""")
check("PvP! Track Humanoids" in lua.eval("_G.ForeverSensePillFrame.line2:GetText()"), "Scenario 6E: Blocked combat SetTracking surfaces gold pill 'PvP! Track Humanoids'")
check(lua.eval("#BLOCKED_LOG") == 0, f"Scenario 6E: 0 secure frame lockdown violations! Got {lua.eval('#BLOCKED_LOG')}")

lua.execute("""
STATE.blockSetTracking = false
STATE.inCombat = false; STATE.playerAffectingCombat = false
STATE.inInstance = false; STATE.instanceType = "none"
FireEvent("PLAYER_REGEN_ENABLED")
""")

# 6F: 2D Bounding-Box Overlap Audit Across ALL Frames (10 Hunter Trackers!) in BOTH Themes (Navy & Standard WoW Questie)
lua.execute("""
_G.ForeverSense:ToggleSettingsFrame()
_G.ForeverSense:ShowGuide(1, true)
-- Trigger tooltip rendering too
local onEnterSwap = _G.ForeverSenseSwapBtn:GetScript("OnEnter")
if onEnterSwap then onEnterSwap(_G.ForeverSenseSwapBtn) end
local onEnterPvPCB = _G.ForeverSenseSettingsFrame.ctrl.cbHunterPvP:GetScript("OnEnter")
if onEnterPvPCB then onEnterPvPCB(_G.ForeverSenseSettingsFrame.ctrl.cbHunterPvP) end
""")
tooltip_dump = "\n".join(lua.eval("GameTooltip._lines").values())
check("Hunter PvP" in tooltip_dump, "Scenario 6F: Hunter PvP tooltip renders cleanly")

for theme_mode in ("navy", "wow"):
    lua.execute(f"""
    _G.ForeverSense:GetSettings().theme = "{theme_mode}"
    _G.ForeverSense:RefreshAllUI()
    """)
    for fname in ("ForeverSensePillFrame", "ForeverSenseIconStrip", "ForeverSenseSettingsFrame", "ForeverSenseGuideFrame"):
        if fname == "ForeverSenseGuideFrame":
            for step in range(1, 5):
                lua.execute(f"_G.ForeverSense:ShowGuide({step}, true)")
                ov = list(lua.eval(f"ResolveFrameRects(_G.{fname})").values())
                check(len(ov) == 0, f"2D Overlap in {fname} (step {step}, theme={theme_mode}): {ov}")
        else:
            ov = list(lua.eval(f"ResolveFrameRects(_G.{fname})").values())
            check(len(ov) == 0, f"2D Overlap in {fname} (10 trackers, theme={theme_mode}): {ov}")

check(lua.eval("#FORBIDDEN_LOG") == 0, "0 forbidden API calls across entire suite")
check(lua.eval("#BLOCKED_LOG") == 0, "0 combat lockdown secure violations across entire suite")
print("[PASS 6] Scenario 6: Post-combat restore, Druid isolation, /fs pvp, blocked pill fallback & 0 2D overlaps in both themes!")
print(f"\nALL {PASS_COUNT}/{PASS_COUNT} FOREVERSENSE v1.2.0 (FU-128) VERIFICATION GATES PASSED!")
