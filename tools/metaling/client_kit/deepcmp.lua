-- deepcmp.lua A B : with PRE prelude; compares all tables of A and B ignoring string values that are korean in A
local base=setmetatable({}, {__index=_G}) local PRE=os.getenv("PRE")
if PRE and PRE~="" then for f in PRE:gmatch("[^:]+") do local c=assert(loadfile(f)) setfenv(c,base) c() end end
local function ld(f) local e=setmetatable({}, {__index=base}) local c=assert(loadfile(f)) setfenv(c,e) pcall(c) return e end
local a,b=ld(arg[1]),ld(arg[2]) local diffs=0
local function cmp(x,y,p) if type(x)~=type(y) then diffs=diffs+1 if diffs<5 then print("type diff",p) end return end
 if type(x)=="table" then local sl=true for k,v in pairs(x) do if type(k)~="number" or type(v)~="string" then sl=false end end if sl and next(x) then return end for k,v in pairs(x) do cmp(v,y[k],p.."."..tostring(k)) end
 elseif type(x)=="string" and x:find("[\128-\255]") then return
 elseif x~=y then diffs=diffs+1 if diffs<5 then print("diff",p,tostring(x),tostring(y)) end end end
for k,v in pairs(a) do if type(v)=="table" then cmp(v,rawget(b,k),k) end end
print("structural differences (ignoring translated text):",diffs)
