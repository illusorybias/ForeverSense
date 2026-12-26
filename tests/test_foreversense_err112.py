#!/usr/bin/env python3
"""
ForeverSense v1.1.0.01 (ERR-112) Comprehensive Triple-Check Lua Runtime, Behavioral & 2D Layout Verification Suite
Verifies:
  0. Static lua_validator.py (0 errors), Rule 10.2 version 1.1.0.01 parity across .toc/Core/CHANGELOG/README, and .pkgmeta ignores tests/
  1. Scenario 1: Login / PLAYER_ENTERING_WORLD with 1 locked tracker (Find Herbs) and NO tracking buff active (or stale wrong buff)
     -> immediately calls C_Minimap.SetTracking for Find Herbs!
  2. Scenario 2: 2 trackers cycling (Find Minerals active), user unchecks Find Minerals on ForeverSenseIconStrip leaving ONLY Find Herbs
     -> does NOT get stuck in "Yielding (Find Minerals)"; immediately switches tracking to Find Herbs!
     + Case C genuine external manual override after lock is active -> yields politely until manual buff drops, then auto-restores locked spell!
  3. Scenario 3: Player dies & resurrects (PLAYER_DEAD -> buff lost -> PLAYER_ALIVE / PLAYER_UNGHOST, both immediate & 0.35s delayed flag)
     while locked on 1 tracker -> immediately re-applies locked tracking buff upon resurrection!
  4. Scenario 4: Tracking buff drops during Combat Lockdown -> queues _pendingSingleLock = true with 0 protected errors, then immediately
     switches on PLAYER_REGEN_ENABLED! Plus 0.50s anti-spam throttle, max-retry infinite-loop guard, casting/loot/taxi recovery & Druid Cat Form (5225)!
  5. Scenario 5: City (IsResting() == true) & Instance (IsInInstance() == true) with pauseInCity=true & pauseInInstance=true
     -> STILL activates the 1 missing locked tracker once and stays 0.00 ms dormant (cycleTicker == nil)!
  6. Scenario 6: 2+ trackers N-way round-robin auto-cycle, all 9 safety pause gates, WOWEngineDB.uiTheme + WOWEngineDB.theme sync,
     strict C++ rawequal(self, widget) dot-vs-colon enforcement, and 0 2D bounding-box overlaps across all UI frames & themes!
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
# Gate 0: Static Validator, Version Synchronization & .pkgmeta Check
# ============================================================================
errs = lua_validator.validate_repo(FS_ROOT)
check(len(errs) == 0, f"lua_validator failed on ForeverSense: {errs}")

toc_txt = (FS_ROOT / "ForeverSense.toc").read_text(encoding="utf-8")
core_txt = (FS_ROOT / "ForeverSenseCore.lua").read_text(encoding="utf-8")
changelog_txt = (FS_ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
readme_txt = (FS_ROOT / "README.md").read_text(encoding="utf-8")
pkgmeta_txt = (FS_ROOT / ".pkgmeta").read_text(encoding="utf-8")

toc_ver_m = re.search(r"^## Version:\s*(\S+)\s*$", toc_txt, re.M)
check(toc_ver_m is not None, "ForeverSense.toc must have ## Version")
cur_ver = toc_ver_m.group(1)
check(f'FS.VERSION = "{cur_ver}"' in core_txt, f'ForeverSenseCore.lua must set FS.VERSION = "{cur_ver}"')
check(f"## {cur_ver} " in changelog_txt and "## 1.1.0.01 " in changelog_txt, f"CHANGELOG.md must document {cur_ver} and 1.1.0.01")
check(f"v{cur_ver}" in readme_txt, f"README.md must reference v{cur_ver}")
check("  - tests" in pkgmeta_txt and "  - tests/*" in pkgmeta_txt, ".pkgmeta must ignore tests and tests/*")
print(f"[PASS 0] lua_validator.py 0 errors, version {cur_ver} synced, .pkgmeta ignores tests/")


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
    inCombat = false,
    isDead = false,
    isResting = false,
    inInstance = false,
    instanceType = "none",
    isAFK = false,
    onTaxi = false,
    isFlying = false,
    castingSpell = "",
    channelingSpell = "",
    inCatForm = false,
    asyncSetTracking = false, -- when true, SetTracking does NOT immediately mutate active or fire MINIMAP_UPDATE_TRACKING
    blockSetTracking = false, -- when true, SetTracking throws an error
    trackers = {
        { name = "Find Minerals",   texture = "Interface\\Icons\\Spell_Nature_Earthquake", active = false, type = "spell", spellID = 2580 },
        { name = "Find Herbs",      texture = "Interface\\Icons\\INV_Misc_Flower_02",      active = false, type = "spell", spellID = 2383 },
        { name = "Track Beasts",    texture = "Interface\\Icons\\Ability_Tracking",        active = false, type = "spell", spellID = 1494 },
        { name = "Mailbox",         texture = "Interface\\Minimap\\Tracking\\Mailbox",     active = true,  type = "town",  spellID = nil  },
    },
    knownSpells = {
        [2580] = true,
        [2383] = true,
        [1494] = true,
    },
}

function issecretvalue(v) return type(v) == "table" and v.__secret == true end
function GetTime() return STATE.nowMono end
function InCombatLockdown() return STATE.inCombat == true end
function UnitIsDeadOrGhost(u) return u == "player" and STATE.isDead == true end
function IsResting() return STATE.isResting == true end
function IsInInstance() return STATE.inInstance == true, STATE.instanceType or "none" end
function UnitIsAFK(u) return u == "player" and STATE.isAFK == true end
function UnitOnTaxi(u) return u == "player" and STATE.onTaxi == true end
function IsFlying() return STATE.isFlying == true end
function UnitCastingInfo(u) return (u == "player" and STATE.castingSpell ~= "") and STATE.castingSpell or nil end
function UnitChannelInfo(u) return (u == "player" and STATE.channelingSpell ~= "") and STATE.channelingSpell or nil end
function IsSpellKnown(spellID) return STATE.knownSpells[tonumber(spellID) or 0] == true end
function IsUsableSpell(spellOrName)
    if spellOrName == 5225 or spellOrName == "Track Humanoids" then
        return STATE.inCatForm == true
    end
    return true
end
function GetCursorPosition() return 500, 500 end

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
            on = (on == true),
            at = STATE.nowMono,
            inCombat = STATE.inCombat == true,
            isDead = STATE.isDead == true,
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
    while guard < 1500 do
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
    function w:SetSize(width, height) self._width = tonumber(width) or self._width; self._height = tonumber(height) or self._height end
    function w:SetWidth(width) self._width = tonumber(width) or self._width end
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
                local spellName = string.sub(mt, 7)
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

# Pre-seed Scenario 1 character DB: 1 locked tracker (Find Herbs, id:2383) and NO tracking buff active!
lua.execute("""
_G.ForeverSenseDB = { settings = { guideSeen = true } }
_G.ForeverSenseCharDB = {
    defaultsInitialized = true,
    selectedTrackers = {
        ["id:2383"] = true, -- Find Herbs locked ONLY
    },
}
""")

# Load TOC files in exact order
ns_tbl = lua.table()
load_fn = lua.eval("load or loadstring")
toc_lines = toc_txt.splitlines()
loaded_files = []
for raw in toc_lines:
    line = raw.strip()
    if not line or line.startswith("#"):
        continue
    fpath = FS_ROOT / line
    check(fpath.exists(), f"TOC file missing: {fpath}")
    chunk = load_fn(fpath.read_text(encoding="utf-8"), f"@{fpath.name}")
    chunk("ForeverSense", ns_tbl)
    loaded_files.append(fpath.name)

check(loaded_files == ["IllusoryBiasHub.lua", "ForeverSenseCore.lua", "ForeverSenseUI.lua"], f"Unexpected TOC load order: {loaded_files}")
print("[PASS 0B] TOC files loaded cleanly with strict rawequal(self, widget) wrapper")


# ============================================================================
# Scenario 1: Login / PLAYER_ENTERING_WORLD with 1 locked tracker & NO buff
# ============================================================================
lua.execute("""
FireEvent("PLAYER_LOGIN")
FireEvent("PLAYER_ENTERING_WORLD")
""")

fs = lua.eval("_G.ForeverSense")
log_len = lua.eval("#SET_TRACKING_LOG")
check(log_len == 1, f"Scenario 1: Expected exactly 1 SetTracking call on unbuffed login, got {log_len}")
check(lua.eval("SET_TRACKING_LOG[1].idx == 2 and SET_TRACKING_LOG[1].on == true"), "Scenario 1: Expected SetTracking(2, true) for Find Herbs")
check(fs.activeKey == "id:2383", f"Scenario 1: Expected activeKey == 'id:2383', got {fs.activeKey}")
check(fs.pauseReason == "SINGLE_LOCK", f"Scenario 1: Expected pauseReason == 'SINGLE_LOCK', got {fs.pauseReason}")
check(fs.cycleTicker is None, "Scenario 1: cycleTicker must remain nil (0.00 ms dormant) once Single-Lock is satisfied")
check("Find Herbs" in lua.eval("_G.ForeverSensePillFrame.line1:GetText()"), "Scenario 1: Pill line1 must display Find Herbs")
check("Single Tracker Locked" in lua.eval("_G.ForeverSensePillFrame.line2:GetText()"), "Scenario 1: Pill line2 must display Single Tracker Locked")
check(lua.eval("_G.ForeverSenseSwapBtn:GetAttribute('macrotext1')") == "/cast Find Herbs", "Scenario 1: Secure button must be armed to /cast Find Herbs")

# Advance 1.5s login timer -> must NOT spam SetTracking again since Find Herbs is already active!
lua.execute("AdvanceTime(2.0)")
check(lua.eval("#SET_TRACKING_LOG") == 1, "Scenario 1: 1.5s post-login check must NOT spam duplicate SetTracking when already active")

# Scenario 1B: Reload / Zone-in while WRONG leftover buff (Find Minerals) was active before lock was satisfied
lua.execute("""
SET_TRACKING_LOG = {}
FS_REF = _G.ForeverSense
FS_REF._singleLockAppliedKey = nil
FS_REF._singleLockConfirmedByAPI = false
FS_REF._externalOverrideKey = nil
FS_REF._lastSingleLockAttemptAt = 0
STATE.trackers[1].active = true  -- Find Minerals left active
STATE.trackers[2].active = false -- Find Herbs NOT active
FireEvent("PLAYER_ENTERING_WORLD")
""")
check(lua.eval("#SET_TRACKING_LOG") == 1 and lua.eval("SET_TRACKING_LOG[1].idx") == 2, "Scenario 1B: Must switch from leftover Find Minerals to locked Find Herbs on zone/login")
check(fs.activeKey == "id:2383" and fs.unselectedActiveName is None, "Scenario 1B: Find Herbs active and unselectedActiveName == nil")
print("[PASS 1] Scenario 1: Unbuffed & stale-buff login/zone immediately activates locked tracker (0 duplicate calls, 0 tickers)")


# ============================================================================
# Scenario 2: 2 Trackers Cycling (Minerals active) -> User Unchecks Minerals
#             on Icon Strip -> Immediately Switches to Locked Find Herbs!
#             + Case C Post-Lock External Manual Override & Auto-Recovery
# ============================================================================
lua.execute("""
AdvanceTime(1.0)
-- Enable Find Minerals too so 2 trackers are cycling (Minerals + Herbs)
_G.ForeverSense:ToggleTrackerEnabled("id:2580", true)
-- Swap until Find Minerals (idx=1, id:2580) is the currently active tracker
SetActiveSpellTrackerExternal(2580)
assert(_G.ForeverSense.activeKey == "id:2580", "Precondition: Find Minerals must be active")
assert(_G.ForeverSense.cycleTicker ~= nil, "Precondition: cycleTicker must run with 2 enabled trackers")
SET_TRACKING_LOG = {}

-- Click Button #1 (Find Minerals) on ForeverSenseIconStrip to uncheck it, leaving ONLY Find Herbs!
_G.ForeverSenseIconStrip.btns[1]:Click("LeftButton")
""")

check(fs.unselectedActiveName is None, f"Scenario 2: Must NOT set unselectedActiveName when unchecking active tracker! Got {fs.unselectedActiveName}")
check(lua.eval("#SET_TRACKING_LOG") == 1 and lua.eval("SET_TRACKING_LOG[1].idx") == 2, "Scenario 2: Must immediately call SetTracking(2, true) for Find Herbs")
check(fs.activeKey == "id:2383", f"Scenario 2: activeKey must be 'id:2383' (Find Herbs), got {fs.activeKey}")
check(fs.pauseReason == "SINGLE_LOCK", f"Scenario 2: pauseReason must be 'SINGLE_LOCK', got {fs.pauseReason}")
check(fs.cycleTicker is None, "Scenario 2: cycleTicker must cancel immediately when locking down to 1 tracker")

# Scenario 2B (Case C): While Find Herbs is locked & confirmed active, player manually picks Track Beasts from Blizzard minimap menu
lua.execute("""
SET_TRACKING_LOG = {}
AdvanceTime(1.0)
SetActiveSpellTrackerExternal(1494) -- External manual click on Track Beasts
""")
check(lua.eval("#SET_TRACKING_LOG") == 0, "Scenario 2B (Case C): Must respect post-lock external manual override without immediately overwriting it")
check(fs.pauseReason == "OTHER_TRACK", f"Scenario 2B: Expected pauseReason == 'OTHER_TRACK', got {fs.pauseReason}")
check(fs.unselectedActiveName == "Track Beasts", f"Scenario 2B: Expected Yielding (Track Beasts), got {fs.unselectedActiveName}")

# Now that external manual Track Beasts buff drops/cancels (activeKey -> nil) -> must immediately re-load locked Find Herbs!
lua.execute("""
SetActiveSpellTrackerExternal(nil) -- Manual buff cancelled / lost
""")
check(lua.eval("#SET_TRACKING_LOG") == 1 and lua.eval("SET_TRACKING_LOG[1].idx") == 2, "Scenario 2C: When temporary manual buff drops to nil, must immediately re-apply locked Find Herbs!")
check(fs.activeKey == "id:2383" and fs.pauseReason == "SINGLE_LOCK", "Scenario 2C: Restored Find Herbs in SINGLE_LOCK")
print("[PASS 2] Scenario 2: Unchecking active tracker switches immediately to locked tracker (zero false Yielding) + Case C override & recovery")


# ============================================================================
# Scenario 3: Player Dies & Resurrects While Locked on 1 Tracker (Track Beasts)
# ============================================================================
lua.execute("""
AdvanceTime(1.0)
-- Switch single lock from Find Herbs OFF -> Track Beasts (id:1494, idx=3) ON
_G.ForeverSense:ToggleTrackerEnabled("id:2383", true)
_G.ForeverSense:ToggleTrackerEnabled("id:1494", true)
assert(_G.ForeverSense.activeKey == "id:1494", "Precondition: Track Beasts must be locked & active")

SET_TRACKING_LOG = {}
-- Player dies and tracking buff is cleared by server
STATE.isDead = true
for _, r in ipairs(STATE.trackers) do if r.type == "spell" then r.active = false end end
FireEvent("PLAYER_DEAD")
FireEvent("MINIMAP_UPDATE_TRACKING")
""")

check(lua.eval("#SET_TRACKING_LOG") == 0, "Scenario 3: Must NOT call SetTracking while dead")
check(fs._pendingSingleLock is True, "Scenario 3: Must set _pendingSingleLock = true while dead")
check("Click or Wait: Beasts" in lua.eval("_G.ForeverSensePillFrame.line2:GetText()"), "Scenario 3: Pill line2 must indicate Click or Wait: Beasts while dead")
check("Queued - Dead" in lua.eval("_G.ForeverSense:FormatPauseLabel(_G.ForeverSense.pauseReason)"), "Scenario 3: Status label must show Single Lock (Queued - Dead)")

# Player resurrects immediately on PLAYER_UNGHOST
lua.execute("""
AdvanceTime(1.0)
STATE.isDead = false
FireEvent("PLAYER_ALIVE")
FireEvent("PLAYER_UNGHOST")
""")
check(lua.eval("#SET_TRACKING_LOG") == 1 and lua.eval("SET_TRACKING_LOG[1].idx") == 3, "Scenario 3: Must immediately re-apply Track Beasts on resurrection")
check(fs.activeKey == "id:1494" and fs._pendingSingleLock is False, "Scenario 3: Track Beasts active and _pendingSingleLock cleared")

# Scenario 3B: Delayed server resurrection state (UnitIsDeadOrGhost still true on frame 0 of PLAYER_ALIVE, clears 0.15s later)
lua.execute("""
AdvanceTime(1.0)
SET_TRACKING_LOG = {}
STATE.isDead = true
for _, r in ipairs(STATE.trackers) do if r.type == "spell" then r.active = false end end
FireEvent("PLAYER_DEAD")
FireEvent("MINIMAP_UPDATE_TRACKING")
-- PLAYER_ALIVE fires 1 frame before UnitIsDeadOrGhost clears
FireEvent("PLAYER_ALIVE")
assert(#SET_TRACKING_LOG == 0, "Still dead on frame 0")
STATE.isDead = false
AdvanceTime(0.5) -- 0.35s post-PLAYER_ALIVE timer fires!
""")
check(lua.eval("#SET_TRACKING_LOG") == 1 and lua.eval("SET_TRACKING_LOG[1].idx") == 3, "Scenario 3B: 0.35s post-resurrection settle check must catch delayed ghost flag clear")
check(fs.activeKey == "id:1494", "Scenario 3B: Track Beasts restored")
print("[PASS 3] Scenario 3: Death & resurrection (both immediate and delayed server flag) auto-restores locked tracker")


# ============================================================================
# Scenario 4: Combat Lockdown Deferral -> Immediate Activation on PLAYER_REGEN_ENABLED
#             + Casting/Loot/Taxi Recovery + 0.50s Throttle / Max-Retry Guard + Druid Cat Form
# ============================================================================
lua.execute("""
AdvanceTime(1.0)
SET_TRACKING_LOG = {}
BLOCKED_LOG = {}
STATE.inCombat = true
FireEvent("PLAYER_REGEN_DISABLED")
-- Tracking buff drops mid-combat
for _, r in ipairs(STATE.trackers) do if r.type == "spell" then r.active = false end end
FireEvent("MINIMAP_UPDATE_TRACKING")
""")

check(lua.eval("#SET_TRACKING_LOG") == 0, "Scenario 4: Must NOT call SetTracking during InCombatLockdown")
check(lua.eval("#BLOCKED_LOG") == 0, f"Scenario 4: Must produce 0 combat lockdown blocked calls! Got {lua.eval('#BLOCKED_LOG')}")
check(fs._pendingSingleLock is True, "Scenario 4: _pendingSingleLock must be true during combat")
check("Queued - Combat" in lua.eval("_G.ForeverSense:FormatPauseLabel(_G.ForeverSense.pauseReason)"), "Scenario 4: Must show Single Lock (Queued - Combat)")

lua.execute("""
AdvanceTime(1.0)
STATE.inCombat = false
FireEvent("PLAYER_REGEN_ENABLED")
""")
check(lua.eval("#SET_TRACKING_LOG") == 1 and lua.eval("SET_TRACKING_LOG[1].idx") == 3, "Scenario 4: Must immediately activate Track Beasts on PLAYER_REGEN_ENABLED")
check(fs.activeKey == "id:1494" and fs._pendingSingleLock is False, "Scenario 4: Track Beasts active after combat")
check(lua.eval("#BLOCKED_LOG") == 0, "Scenario 4: 0 blocked secure frame calls across entire combat lifecycle")

# Scenario 4B: Casting, Looting & Taxi transient blockers recover automatically when finished
lua.execute("""
AdvanceTime(1.0)
SET_TRACKING_LOG = {}
STATE.castingSpell = "Hearthstone"
for _, r in ipairs(STATE.trackers) do if r.type == "spell" then r.active = false end end
FireEvent("MINIMAP_UPDATE_TRACKING")
assert(#SET_TRACKING_LOG == 0 and _G.ForeverSense._pendingSingleLock == true, "Deferred while casting")
STATE.castingSpell = ""
FireEvent("UNIT_SPELLCAST_STOP", "player")
""")
check(lua.eval("#SET_TRACKING_LOG") == 1 and fs.activeKey == "id:1494", "Scenario 4B: Re-applied immediately on UNIT_SPELLCAST_STOP")

lua.execute("""
AdvanceTime(1.0)
SET_TRACKING_LOG = {}
STATE.onTaxi = true
for _, r in ipairs(STATE.trackers) do if r.type == "spell" then r.active = false end end
FireEvent("MINIMAP_UPDATE_TRACKING")
assert(#SET_TRACKING_LOG == 0 and _G.ForeverSense._pendingSingleLock == true, "Deferred while on taxi")
STATE.onTaxi = false
FireEvent("PLAYER_CONTROL_GAINED")
""")
check(lua.eval("#SET_TRACKING_LOG") == 1 and fs.activeKey == "id:1494", "Scenario 4C: Re-applied immediately on PLAYER_CONTROL_GAINED after flight path")

# Scenario 4D: 0.50s Anti-Spam Throttle & Max-Retry Infinite-Loop Guard when async server doesn't update GetTrackingInfo
lua.execute("""
AdvanceTime(1.0)
SET_TRACKING_LOG = {}
STATE.asyncSetTracking = true -- Simulate server ignoring SetTracking packets completely
for _, r in ipairs(STATE.trackers) do if r.type == "spell" then r.active = false end end
-- Hammer MINIMAP_UPDATE_TRACKING 10 times within 0.10s
for i = 1, 10 do
    FireEvent("MINIMAP_UPDATE_TRACKING")
    AdvanceTime(0.01)
end
""")
check(lua.eval("#SET_TRACKING_LOG") == 1, f"Scenario 4D: 0.50s throttle must allow only 1 attempt in 0.10s burst, got {lua.eval('#SET_TRACKING_LOG')}")
lua.execute("""
AdvanceTime(2.0) -- Post-throttle coalesced verify check runs once and stops with 0 timers!
""")
post_burst_calls = lua.eval("#SET_TRACKING_LOG")
check(post_burst_calls == 2, f"Scenario 4D: Expected 1 immediate + 1 post-throttle verify call (2 total) after burst, got {post_burst_calls}")
lua.execute("""
-- Even if MINIMAP_UPDATE_TRACKING keeps firing every 1.0s while server refuses to apply buff, cap strictly at 3!
for i = 1, 5 do
    AdvanceTime(1.0)
    FireEvent("MINIMAP_UPDATE_TRACKING")
end
""")
max_calls = lua.eval("#SET_TRACKING_LOG")
check(max_calls == 3, f"Scenario 4D: Max-retry cap (3) must halt retries cleanly with 0 infinite loop, got {max_calls}")
lua.execute("""
STATE.asyncSetTracking = false
FireEvent("PLAYER_ENTERING_WORLD")
""")
check(fs.activeKey == "id:1494", "Scenario 4D: Next zone/state event resets retry count and succeeds cleanly")

# Scenario 4E: Druid Cat Form (5225 Track Humanoids) shapeshift activation
lua.execute(r"""
AdvanceTime(1.0)
table.insert(STATE.trackers, { name = "Track Humanoids", texture = "Interface\\Icons\\Ability_Tracking", active = false, type = "spell", spellID = 5225 })
STATE.knownSpells[5225] = true
STATE.inCatForm = false
for _, r in ipairs(STATE.trackers) do if r.type == "spell" then r.active = false end end
_G.ForeverSenseCharDB.selectedTrackers = { ["id:5225"] = true }
FireEvent("SPELLS_CHANGED")
assert(_G.ForeverSense.pauseReason == "NONE_ENABLED", "Out of Cat Form, Track Humanoids (5225) is unusable -> NONE_ENABLED")
SET_TRACKING_LOG = {}
STATE.inCatForm = true
FireEvent("UPDATE_SHAPESHIFT_FORM")
""")
check(lua.eval("#SET_TRACKING_LOG") == 1 and fs.activeKey == "id:5225", "Scenario 4E: Shifting into Druid Cat Form immediately activates locked Track Humanoids (5225)")
# Clean up Druid tracker back to 3 trackers
lua.execute("""
table.remove(STATE.trackers, 4)
STATE.knownSpells[5225] = nil
_G.ForeverSenseCharDB.selectedTrackers = { ["id:2383"] = true }
for _, r in ipairs(STATE.trackers) do if r.type == "spell" then r.active = false end end
AdvanceTime(1.0)
FireEvent("SPELLS_CHANGED")
""")
print("[PASS 4] Scenario 4: Combat lockdown deferral, cast/taxi recovery, 0.50s throttle, max-retry guard & Druid Cat Form all PASS")


# ============================================================================
# Scenario 5: Rested City & Dungeon/BG Instance with pauseInCity=true & pauseInInstance=true
#             -> Single-Tracker Lock STILL Activates Missing Buff Once (0.00 ms Dormant After!)
# ============================================================================
lua.execute("""
AdvanceTime(1.0)
_G.ForeverSense:GetSettings().pauseInCity = true
_G.ForeverSense:GetSettings().pauseInInstance = true
STATE.isResting = true
STATE.inInstance = true
STATE.instanceType = "party"
SET_TRACKING_LOG = {}
for _, r in ipairs(STATE.trackers) do if r.type == "spell" then r.active = false end end
FireEvent("PLAYER_ENTERING_WORLD")
""")

check(lua.eval("#SET_TRACKING_LOG") == 1 and lua.eval("SET_TRACKING_LOG[1].idx") == 2, "Scenario 5: Must STILL activate missing locked Find Herbs inside City + Dungeon!")
check(fs.activeKey == "id:2383" and fs.pauseReason == "SINGLE_LOCK", "Scenario 5: Active Find Herbs in SINGLE_LOCK inside City + Dungeon")
check(fs.cycleTicker is None, "Scenario 5: cycleTicker must remain nil (0.00 ms dormant) once locked buff is active")

lua.execute("""
STATE.isResting = false
STATE.inInstance = false
STATE.instanceType = "none"
""")
print("[PASS 5] Scenario 5: City & Instance pause gates do NOT block 1-time Single-Lock activation, staying 0.00 ms dormant after")


# ============================================================================
# Scenario 6: 2+ Trackers N-Way Round-Robin Auto-Cycle, 9 Safety Gates,
#             WOWEngine Dual-Theme Sync (uiTheme & theme) & 0 2D Overlaps!
# ============================================================================
lua.execute("""
AdvanceTime(1.0)
_G.ForeverSenseCharDB.selectedTrackers = {
    ["id:2580"] = true, -- Find Minerals
    ["id:2383"] = true, -- Find Herbs
    ["id:1494"] = true, -- Track Beasts
}
SetActiveSpellTrackerExternal(2580) -- Start on Find Minerals
_G.ForeverSense:SetInterval(3, true)
_G.ForeverSense:SetAutoCycle(true, true)
""")
check(fs.cycleTicker is not None, "Scenario 6: cycleTicker must run when 3 trackers are enabled")
lua.execute("AdvanceTime(3.3)")
check(fs.activeKey == "id:2383", f"Scenario 6: Tick 1 expected Find Herbs ('id:2383'), got {fs.activeKey}")
lua.execute("AdvanceTime(3.1)")
check(fs.activeKey == "id:1494", f"Scenario 6: Tick 2 expected Track Beasts ('id:1494'), got {fs.activeKey}")
lua.execute("AdvanceTime(3.1)")
check(fs.activeKey == "id:2580", f"Scenario 6: Tick 3 expected wrap to Find Minerals ('id:2580'), got {fs.activeKey}")

# Test all 9 Safety Pause Gates with >= 2 enabled trackers
gate_checks = [
    ("STATE.inCombat = true", "COMBAT", "STATE.inCombat = false"),
    ("STATE.isDead = true", "DEAD", "STATE.isDead = false"),
    ("STATE.castingSpell = 'Mining'", "CASTING", "STATE.castingSpell = ''"),
    ("_G.ForeverSense.isLooting = true", "LOOTING", "_G.ForeverSense.isLooting = false"),
    ("STATE.onTaxi = true", "FLIGHT", "STATE.onTaxi = false"),
    ("STATE.isAFK = true", "AFK", "STATE.isAFK = false"),
    ("STATE.inInstance = true; STATE.instanceType = 'raid'", "INSTANCE", "STATE.inInstance = false; STATE.instanceType = 'none'"),
    ("STATE.isResting = true", "CITY", "STATE.isResting = false"),
]
for set_code, expected_reason, reset_code in gate_checks:
    lua.execute(set_code)
    got = lua.eval("_G.ForeverSense:EvaluatePauseReason()")
    check(got == expected_reason, f"Scenario 6 Gate Check: Expected {expected_reason}, got {got}")
    lua.execute(reset_code)

# Gate #9 in 2+ tracker mode (external unselected 4th spell tracker)
lua.execute(r"""
table.insert(STATE.trackers, { name = "Sense Undead", texture = "Interface\\Icons\\Spell_Holy_SenseUndead", active = false, type = "spell", spellID = 5502 })
SetActiveSpellTrackerExternal(5502)
""")
check(lua.eval("_G.ForeverSense:EvaluatePauseReason()") == "OTHER_TRACK", "Scenario 6 Gate #9: External unselected Sense Undead must yield OTHER_TRACK")
lua.execute("SetActiveSpellTrackerExternal(2580)")

# Live WOWEngine Dual-Theme Sync (WOWEngineDB.uiTheme & WOWEngineDB.theme)
lua.execute("""
_G.WOWEngineDB = { uiTheme = "wow" }
_G.ForeverSense:AttachWOWEngine({ Brand = "IllusoryBias" })
""")
check(lua.eval("_G.ForeverSense:GetActiveTheme()") == "wow", "Scenario 6 Theme: WOWEngineDB.uiTheme='wow' must resolve to 'wow'")
lua.execute('_G.WOWEngineDB = { uiTheme = "default", theme = "wow" }')
check(lua.eval("_G.ForeverSense:GetActiveTheme()") == "navy", "Scenario 6 Theme: WOWEngineDB.uiTheme='default' must take priority and resolve to 'navy'")
lua.execute('_G.WOWEngineDB = { theme = "standard" }')
check(lua.eval("_G.ForeverSense:GetActiveTheme()") == "wow", "Scenario 6 Theme: Legacy WOWEngineDB.theme='standard' must resolve to 'wow'")
lua.execute("_G.ForeverSense.wowEngineNS = nil; _G.WOWEngineDB = nil")

# Add 6 more trackers (10 total, testing multi-row icon strip + all 10 settings checkboxes!) and run 2D Overlap Solver across BOTH themes!
lua.execute(r"""
local extra = {
    { name = "Track Humanoids",  texture = "Interface\\Icons\\Spell_Holy_PrayerOfHealing", spellID = 19883 },
    { name = "Track Undead",     texture = "Interface\\Icons\\Spell_Shadow_DarkSummoning", spellID = 19884 },
    { name = "Track Hidden",     texture = "Interface\\Icons\\Ability_Stealth",            spellID = 19885 },
    { name = "Track Elementals", texture = "Interface\\Icons\\Spell_Frost_SummonWaterElemental", spellID = 19880 },
    { name = "Track Demons",     texture = "Interface\\Icons\\Spell_Shadow_SummonFelHunter", spellID = 19878 },
    { name = "Track Giants",     texture = "Interface\\Icons\\Ability_Racial_Avatar",      spellID = 19882 },
}
for _, e in ipairs(extra) do
    table.insert(STATE.trackers, { name = e.name, texture = e.texture, active = false, type = "spell", spellID = e.spellID })
end
FireEvent("SPELLS_CHANGED")
_G.ForeverSense:ToggleSettingsFrame()
_G.ForeverSense:ShowGuide(1, true)
""")

for theme in ("navy", "wow"):
    lua.execute(f'_G.ForeverSense:GetSettings().theme = "{theme}"; _G.ForeverSense:RefreshAllUI()')
    for frame_name in ("ForeverSensePillFrame", "ForeverSenseIconStrip", "ForeverSenseSettingsFrame"):
        ov = lua.eval(f"ResolveFrameRects(_G.{frame_name})")
        ov_list = [ov[i] for i in range(1, len(ov) + 1)]
        check(len(ov_list) == 0, f"2D Overlap in {frame_name} ({theme}): {ov_list}")
    for step in (1, 2, 3, 4):
        lua.execute(f"_G.ForeverSense:ShowGuide({step}, true)")
        ov = lua.eval("ResolveFrameRects(_G.ForeverSenseGuideFrame)")
        ov_list = [ov[i] for i in range(1, len(ov) + 1)]
        check(len(ov_list) == 0, f"2D Overlap in ForeverSenseGuideFrame step {step} ({theme}): {ov_list}")

check(lua.eval("#FORBIDDEN_LOG") == 0, f"Expected 0 FORBIDDEN_LOG entries, got {lua.eval('#FORBIDDEN_LOG')}")
check(lua.eval("#BLOCKED_LOG") == 0, f"Expected 0 BLOCKED_LOG entries, got {lua.eval('#BLOCKED_LOG')}")
print("[PASS 6] Scenario 6: N-way round-robin, all 9 pause gates, WOWEngine uiTheme/theme sync & 0 2D layout overlaps across all frames/themes")

# ============================================================================
# Scenario 7: Full Interactive Widget Script Sweep (OnEnter/OnLeave/Click/Drag),
#             Right-Click Pause/Resume in Single-Lock, Pill Left-Click & Slash Commands
# ============================================================================
lua.execute(r"""
AdvanceTime(1.0)
-- Lock onto 1 tracker (Find Herbs) and test Right-Click Pause -> unbuffed -> Right-Click Resume!
_G.ForeverSenseCharDB.selectedTrackers = { ["id:2383"] = true }
SetActiveSpellTrackerExternal(nil)
assert(_G.ForeverSense.activeKey == "id:2383", "Locked Find Herbs active")

-- Right-Click Pill to Pause
_G.ForeverSenseSwapBtn:Click("RightButton")
assert(_G.ForeverSense.userPaused == true and _G.ForeverSense.pauseReason == "USER_PAUSED", "Paused via Right-Click")

-- Lose buff while User-Paused -> must NOT auto-cast while paused!
SET_TRACKING_LOG = {}
for _, r in ipairs(STATE.trackers) do if r.type == "spell" then r.active = false end end
FireEvent("MINIMAP_UPDATE_TRACKING")
assert(#SET_TRACKING_LOG == 0, "Must not auto-call SetTracking while userPaused == true")

-- Right-Click Pill again to Resume -> must immediately re-load locked Find Herbs!
_G.ForeverSenseSwapBtn:Click("RightButton")
assert(_G.ForeverSense.userPaused == false and #SET_TRACKING_LOG == 1 and _G.ForeverSense.activeKey == "id:2383", "Resumed & immediately re-applied Find Herbs!")

-- Test SetTracking blocked fallback + Left-Click SecureActionButton recovery
STATE.blockSetTracking = true
for _, r in ipairs(STATE.trackers) do if r.type == "spell" then r.active = false end end
_G.ForeverSense._lastSingleLockAttemptAt = 0
FireEvent("MINIMAP_UPDATE_TRACKING")
assert(_G.ForeverSense.setTrackingBlocked == true and _G.ForeverSense.pauseReason == "PROTECTED_FALLBACK", "Graceful PROTECTED_FALLBACK when SetTracking throws")
STATE.blockSetTracking = false
_G.ForeverSense.setTrackingBlocked = false
_G.ForeverSenseSwapBtn:Click("LeftButton")
AdvanceTime(0.25)
assert(_G.ForeverSense.activeKey == "id:2383", "Left-Click on ForeverSenseSwapBtn /cast Find Herbs activated locked spell!")

-- Exercise tooltips (OnEnter/OnLeave), drag handlers, minimap button & all /fs slash commands under rawequal trap
local pill = _G.ForeverSensePillFrame
for _, w in ipairs({ _G.ForeverSenseSwapBtn, pill.stripBtn, _G.ForeverSenseIconStrip.btns[1], _G.ForeverSenseIconStrip.btns[2] }) do
    if w and w._scripts["OnEnter"] then w._scripts["OnEnter"](w) end
    if w and w._scripts["OnLeave"] then w._scripts["OnLeave"](w) end
end
if pill._scripts["OnDragStart"] then pill._scripts["OnDragStart"](pill) end
if pill._scripts["OnDragStop"] then pill._scripts["OnDragStop"](pill) end

_G.ForeverSense:ShowStandaloneMinimapButton()
local mm = _G.ForeverSense.minimapBtn
if mm then
    if mm._scripts["OnEnter"] then mm._scripts["OnEnter"](mm) end
    if mm._scripts["OnLeave"] then mm._scripts["OnLeave"](mm) end
end

local slash = SlashCmdList["FOREVERSENSE"]
slash("")
slash("guide")
slash("strip")
slash("strip")
slash("interval 4")
slash("swap")
slash("pill")
slash("pill")
slash("reset")
slash("theme")
slash("theme")
slash("separate")
slash("separate")
""")
check(lua.eval("_G.ForeverSense.activeKey") == "id:2383", "Scenario 7: Locked Find Herbs active after full UI & slash sweep")
check(lua.eval("#FORBIDDEN_LOG") == 0 and lua.eval("#BLOCKED_LOG") == 0, "Scenario 7: 0 forbidden / 0 blocked calls after full UI sweep")
print("[PASS 7] Scenario 7: Full widget script sweep, Right-Click Pause/Resume, Secure Left-Click fallback & all /fs commands PASS")
print(f"\nALL {PASS_COUNT} FOREVERSENSE v1.1.0.01 (ERR-112) ASSERTIONS PASSED (0 ERRORS)!")
