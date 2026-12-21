-- regress.lua OLD.lub NEW.lub [PRELUDE] : compare two builds of the same file.
-- Reports entries removed, strings that went from no-Hangul to Hangul (regressions), and how many English strings changed wording.
local base=setmetatable({}, {__index=_G})
if arg[3] then local c=assert(loadfile(arg[3])) setfenv(c,base) c() end
local function ld(f) local e=setmetatable({}, {__index=base}) local c=assert(loadfile(f)) setfenv(c,e) pcall(c) return e end
local function hang(s) local i,n=1,#s while i<=n do local b=s:byte(i) if b>=0x81 and i<n then local t=s:byte(i+1) if b>=0xB0 and b<=0xC8 and t>=0xA1 then return true end i=i+2 else i=i+1 end end return false end
local skip={identifiedResourceName=1,unidentifiedResourceName=1,Image=1,backgroundBmp=1}
local A,B=ld(arg[1]),ld(arg[2]) local removed,regress,reworded,newEnglish,ex=0,0,0,0,{}
local function walk(a,b,p)
  for k,v in pairs(a) do local q=p.."."..tostring(k) local w=type(b)=="table" and b[k] or nil
    if type(v)=="table" then walk(v,w,q)
    elseif type(v)=="string" and not skip[k] then
      if w==nil then removed=removed+1 if #ex<6 then ex[#ex+1]="removed "..q end
      elseif not hang(v) and hang(w) then regress=regress+1 if #ex<6 then ex[#ex+1]="REGRESSION "..q end
      elseif hang(v) and not hang(w) then newEnglish=newEnglish+1
      elseif v~=w then reworded=reworded+1 end end end end
for k,v in pairs(A) do if type(v)=="table" then walk(v,rawget(B,k),k) end end
print(string.format("removed %d | regressions %d | newly English %d | English reworded %d", removed, regress, newEnglish, reworded))
for _,e in ipairs(ex) do print("   "..e) end
