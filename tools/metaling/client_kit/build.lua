-- build.lua KR_FILE FUNCS_FILE OUT_SRC ADD_NEW(0/1) EN_FILE [EN_FILE...]
-- Merges English text into the Korean data tables and writes Lua source.
local KR, FUNCS, OUT, ADDNEW = arg[1], arg[2], arg[3], arg[4] == "1"
local ENS = {} for i = 5, #arg do ENS[#ENS+1] = arg[i] end

local PRE = os.getenv("PRE")
local base = setmetatable({}, {__index = _G})
if PRE and PRE ~= "" then for f in PRE:gmatch("[^:]+") do local c = assert(loadfile(f)); setfenv(c, base); c() end end
-- Korean originals are trusted (they come from the client). English sources are third-party (ROenglishRE),
-- so they run in a sandbox: basic Lua only, no io/os/dofile/require/load*, plus the prelude's tables.
-- io.open is stubbed to return nil so their optional "load SystemEN/*_C.lub if present" blocks are skipped.
local function libcopy(t, drop) local c = {} for k, v in pairs(t) do if k ~= drop then c[k] = v end end return c end
local SAFE = { pairs = pairs, ipairs = ipairs, next = next, type = type, tostring = tostring, tonumber = tonumber,
  select = select, unpack = unpack, error = error, assert = assert, pcall = pcall, print = function() end,
  string = libcopy(string, "dump"), table = libcopy(table), math = libcopy(math),
  io = { open = function() return nil end, close = function() end } }
local function sandboxIndex(_, k) local v = SAFE[k]; if v ~= nil then return v end return rawget(base, k) end
local function load(files, sandboxed)
  local env = setmetatable({}, {__index = sandboxed and sandboxIndex or base})
  for _, f in ipairs(files) do
    local c = assert(loadfile(f)); setfenv(c, env)
    local ok, e = pcall(c); if not ok then io.stderr:write("warn running ", f, ": ", tostring(e), "\n") end
  end
  return env
end
local kr, en = load({KR}, false), load(ENS, true)

local EXCLUDE = { identifiedResourceName=true, unidentifiedResourceName=true, Image=true, Server=true }
local function excluded(k) return type(k) == "string" and (EXCLUDE[k] or k:find("ResourceName$") or k:find("Bmp$") or k:find("Spr$")) end
local function korean(s) return type(s) == "string" and s:find("[\128-\255]") ~= nil end

local function isStrList(t)
  if type(t) ~= "table" then return false end
  local n = 0
  for k, v in pairs(t) do n = n + 1; if type(k) ~= "number" or type(v) ~= "string" then return false end end
  return n == #t
end
local function isTblList(t)
  if type(t) ~= "table" or #t == 0 then return false end
  local n = 0
  for k, v in pairs(t) do n = n + 1; if type(k) ~= "number" or type(v) ~= "table" then return false end end
  return n == #t
end
local function sig(t) -- signature from non-string scalars
  local ks = {}
  for k, v in pairs(t) do if type(v) == "number" or type(v) == "boolean" then ks[#ks+1] = tostring(k) .. "=" .. tostring(v) end end
  table.sort(ks); return table.concat(ks, ";")
end

local stat = { replaced = 0, listReplaced = 0, kept = 0, idxMatch = 0, searchMatch = 0, unmatched = 0, added = 0 }
local function copy(v) if type(v) ~= "table" then return v end local r = {} for k, x in pairs(v) do r[k] = copy(x) end return r end

local merge
merge = function(a, b)
  if type(a) == "string" then
    if korean(a) and type(b) == "string" then stat.replaced = stat.replaced + 1; return b end
    if korean(a) then stat.kept = stat.kept + 1 end
    return a
  end
  if type(a) ~= "table" then return a end
  if isStrList(a) then
    local any = false for _, s in ipairs(a) do if korean(s) then any = true break end end
    if any and isStrList(b) and #b > 0 then stat.listReplaced = stat.listReplaced + 1; return copy(b) end
    if any then stat.kept = stat.kept + 1 end
    return copy(a)
  end
  if isTblList(a) and type(b) == "table" then
    local r, used = {}, {}
    for i, el in ipairs(a) do
      local s, m = sig(el), nil
      if type(b[i]) == "table" and sig(b[i]) == s and not used[i] then m = i; stat.idxMatch = stat.idxMatch + 1
      else
        for j, e2 in ipairs(b) do if not used[j] and type(e2) == "table" and sig(e2) == s then m = j; break end end
        if m then stat.searchMatch = stat.searchMatch + 1 else stat.unmatched = stat.unmatched + 1 end
      end
      if m then used[m] = true; r[i] = merge(el, b[m]) else r[i] = copy(el) end
    end
    return r
  end
  local r = {}
  for k, v in pairs(a) do
    if excluded(k) then r[k] = copy(v)
    else r[k] = merge(v, type(b) == "table" and b[k] or nil) end
  end
  return r
end

-- serializer --------------------------------------------------------------
local out = {}
local function w(s) out[#out+1] = s end
local function key(k)
  if type(k) == "number" then return "[" .. (k == math.floor(k) and string.format("%d", k) or string.format("%.17g", k)) .. "]" end
  if type(k) == "string" and k:match("^[%a_][%w_]*$") then return k end
  return "[" .. string.format("%q", k) .. "]"
end
local function sortedKeys(t)
  local ks = {} for k in pairs(t) do ks[#ks+1] = k end
  table.sort(ks, function(x, y)
    local tx, ty = type(x), type(y)
    if tx ~= ty then return tx < ty end
    return x < y
  end)
  return ks
end
local ser
ser = function(v, ind)
  local t = type(v)
  if t == "string" then return string.format("%q", v) end
  if t == "number" then return v == math.floor(v) and string.format("%d", v) or string.format("%.17g", v) end
  if t == "boolean" then return tostring(v) end
  if t ~= "table" then error("cannot serialize " .. t) end
  local parts, n = {}, #v
  local seq, cnt = true, 0
  for k in pairs(v) do cnt = cnt + 1; if type(k) ~= "number" or k < 1 or k > n or k ~= math.floor(k) then seq = false end end
  if cnt ~= n then seq = false end
  if seq then
    for i = 1, n do parts[#parts+1] = ind .. "\t" .. ser(v[i], ind .. "\t") end
  else
    for _, k in ipairs(sortedKeys(v)) do parts[#parts+1] = ind .. "\t" .. key(k) .. " = " .. ser(v[k], ind .. "\t") end
  end
  if #parts == 0 then return "{}" end
  return "{\n" .. table.concat(parts, ",\n") .. "\n" .. ind .. "}"
end

w("-- Built from the Korean client file with English text from ROenglishRE.\n")
w("-- Original translation works of zackdreaver: https://github.com/zackdreaver/ROenglishRE\n")
w("-- Continuated by llchrisll at https://github.com/llchrisll/ROenglishRE\n\n")

-- overrides -----------------------------------------------------------------
-- OVR=file (CP949 Lua returning { {from, to, expected_count}, ... }): after merging, replace each
-- `from` with `to` in every displayed string (sprite/image fields excluded). Matching is aligned to
-- CP949 characters so a pattern can't match across a double-byte boundary. `expected_count`, if
-- given, must equal the number of replacements made or the build fails.
local OVR = os.getenv("OVR")
local overrides = {}
if OVR and OVR ~= "" then overrides = assert(dofile(OVR)) end
local ovrHits = {}
local function replaceAligned(s, from, to, idx)
  if not s:find(from, 1, true) then return s end
  local parts, i, n, last = {}, 1, #s, 1
  while i <= n do
    if s:sub(i, i + #from - 1) == from then
      parts[#parts+1] = s:sub(last, i - 1); parts[#parts+1] = to
      ovrHits[idx] = (ovrHits[idx] or 0) + 1
      i = i + #from; last = i
    else
      i = i + ((s:byte(i) >= 0x81 and i < n) and 2 or 1)
    end
  end
  parts[#parts+1] = s:sub(last)
  return table.concat(parts)
end
local function ovrWalk(t)
  for k, v in pairs(t) do
    if type(v) == "table" then ovrWalk(v)
    elseif type(v) == "string" and not excluded(k) then
      for idx, o in ipairs(overrides) do v = replaceAligned(v, o[1], o[2], idx) end
      t[k] = v
    end
  end
end
function applyOverrides(res) if #overrides > 0 then ovrWalk(res) end end

-- forced values ---------------------------------------------------------------
-- FORCE=file (CP949 Lua data returning { <table> = { [key] = { field = value } } }): after merging,
-- set those fields unconditionally, even where the Korean base is not Korean. Generated files only
-- (forced/itemInfo_true.lua from gen_rathena_names.py: rAthena's item names). Keys missing from the
-- merged table are an error, unless the entry is marked New = true. A field set to false is removed.
local FORCE = os.getenv("FORCE")
local forced = {}
if FORCE and FORCE ~= "" then local c = assert(loadfile(FORCE)); setfenv(c, {}); forced = assert(c()) end
local forceStat = { set = 0, same = 0 }
local function applyForced(name, res)
  local f = forced[name]; if not f then return end
  for k, fields in pairs(f) do
    local e = res[k]
    if fields.New then -- an entry of our own (questnav/new_quests.tsv): create it
      if e ~= nil then error("FORCE: " .. name .. "[" .. tostring(k) .. "] is marked New but exists") end
      e = {}; res[k] = e; fields.New = nil
    end
    if type(e) ~= "table" then error("FORCE: " .. name .. "[" .. tostring(k) .. "] not in the merged table") end
    for field, v in pairs(fields) do
      if v == false then v = nil end -- false: remove the field
      if e[field] == v then forceStat.same = forceStat.same + 1 else e[field] = v; forceStat.set = forceStat.set + 1 end
    end
  end
end

-- spelling ----------------------------------------------------------------------
-- House spellings (user's decision, 2026-12-18, same as the rAthena server): Swordsman, not Swordman;
-- Wootan, not Utan. Applied last, to every displayed string (sprite/image fields excluded), so it also
-- covers text that later ROenglishRE updates bring in. Aligned to CP949 characters. A word after "_" is
-- an internal name and is left alone.
local SPELL = { { "SSwordman", "Swordsman" }, -- typo in an item description
  { "Swordman", "Swordsman" }, { "Swordmen", "Swordsmen" }, { "swordman", "swordsman" }, { "swordmen", "swordsmen" },
  { "Utan", "Wootan", true }, { "utan", "wootan", true } } -- true: whole word (or plural) only
local spellHits = 0
local function respell(s)
  if not (s:find("wordm[ae]n") or s:find("[Uu]tan")) then return s end
  local parts, i, n = {}, 1, #s
  while i <= n do
    local hit
    for _, p in ipairs(SPELL) do
      if s:sub(i, i + #p[1] - 1) == p[1] then
        local prev, rest = s:sub(i - 1, i - 1), s:sub(i + #p[1])
        local ok = not (i > 1 and prev == "_")
        if ok and p[3] then
          local color = i > 7 and s:sub(i - 7, i - 1):find("^%^%x%x%x%x%x%x$")
          ok = (i == 1 or color or not prev:find("%a")) and not rest:find("^s?%l")
        end
        if ok then hit = p; break end
      end
    end
    if hit then parts[#parts+1] = hit[2]; i = i + #hit[1]; spellHits = spellHits + 1
    else
      local len = (s:byte(i) >= 0x81 and i < n) and 2 or 1
      parts[#parts+1] = s:sub(i, i + len - 1); i = i + len
    end
  end
  return table.concat(parts)
end
local function applySpelling(t)
  for k, v in pairs(t) do
    if type(v) == "table" then applySpelling(v)
    elseif type(v) == "string" and not excluded(k) then t[k] = respell(v) end
  end
end

local names = {}
for name, v in pairs(kr) do if type(v) == "table" then names[#names+1] = name end end -- rawpairs: prelude globals live in base, not here
table.sort(names)
local CHUNK = 400
for _, name in ipairs(names) do
  local a, b = kr[name], rawget(en, name)
  local res = merge(a, b)
  if ADDNEW and type(b) == "table" then
    for k, v in pairs(b) do
      if res[k] == nil then
        local c = copy(v); if type(c) == "table" then c.Server = nil end
        res[k] = c; stat.added = stat.added + 1
      end
    end
  end
  applyOverrides(res)
  applyForced(name, res)
  applySpelling(res)
  w(name .. " = {}\n")
  local ks, i = sortedKeys(res), 0
  while i < #ks do
    w("do (function()\n\tlocal T = " .. name .. "\n")
    for j = i + 1, math.min(i + CHUNK, #ks) do
      local k = ks[j]
      w("\tT" .. (type(k) == "string" and ("[" .. string.format("%q", k) .. "]") or key(k)) .. " = " .. ser(res[k], "\t") .. "\n")
    end
    w("end)() end\n")
    i = i + CHUNK
  end
  w("\n")
end
local ovrFail = false
for idx, o in ipairs(overrides) do
  local got = ovrHits[idx] or 0
  if got == 0 or (o[3] and got ~= o[3]) then
    io.stderr:write(string.format("OVERRIDE #%d matched %d time(s), expected %s\n", idx, got, tostring(o[3] or ">0")))
    ovrFail = true
  end
end
if ovrFail then error("override check failed; nothing written") end
local fh = assert(io.open(FUNCS, "rb")); w(fh:read("*a")); fh:close()
local o = assert(io.open(OUT, "wb")); o:write(table.concat(out)); o:close()
io.stderr:write(string.format("%s: strings->EN %d, lists->EN %d, korean kept %d, list-elems idx %d / searched %d / unmatched %d, EN-only added %d\n",
  OUT:match("[^/]+$"), stat.replaced, stat.listReplaced, stat.kept, stat.idxMatch, stat.searchMatch, stat.unmatched, stat.added))
if FORCE and FORCE ~= "" then io.stderr:write(string.format("  forced: set %d, already equal %d\n", forceStat.set, forceStat.same)) end
if spellHits > 0 then io.stderr:write(string.format("  spelling: %d\n", spellHits)) end
