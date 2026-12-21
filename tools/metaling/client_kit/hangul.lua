-- hangul.lua FILE.lub [PRELUDE.lub] : prints path<TAB>string for every displayed string containing Hangul
-- (sprite/image fields skipped). Paths collapse the top-level key to "*". Output is CP949; pipe through iconv to read.
if not arg[1] then io.stderr:write("usage: lua hangul.lua FILE.lub [PRELUDE.lub]\n") os.exit(1) end -- without a file, loadfile reads stdin
local base=setmetatable({}, {__index=_G})
if arg[2] then local c=assert(loadfile(arg[2])) setfenv(c,base) c() end
local e=setmetatable({}, {__index=base}) local c=assert(loadfile(arg[1])) setfenv(c,e) pcall(c)
local skip={identifiedResourceName=1,unidentifiedResourceName=1,Image=1,backgroundBmp=1}
local function hang(s) -- aligned scan: Hangul syllables are lead 0xB0-0xC8, trail 0xA1-0xFE
  local i,n=1,#s while i<=n do local b=s:byte(i) if b>=0x81 and i<n then local t=s:byte(i+1) if b>=0xB0 and b<=0xC8 and t>=0xA1 then return true end i=i+2 else i=i+1 end end return false end
local function walk(t,p,top) for k,v in pairs(t) do local q=p.."."..tostring(k)
  if type(v)=="table" then walk(v, top and (p..".*") or q, false)
  elseif type(v)=="string" and not skip[k] and hang(v) then print(q.."\t"..v) end end end
for k,v in pairs(e) do if type(v)=="table" then walk(v,k,true) end end
