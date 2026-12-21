local function load(fs) local env=setmetatable({}, {__index=_G}) for _,f in ipairs(fs) do local c=assert(loadfile(f)) setfenv(c,env) pcall(c) end return env end
local kr=load({arg[1]}) local t={} for i=2,#arg do t[#t+1]=arg[i] end local en=load(t)
local stats={}
local function walk(a,b,path)
  for k,v in pairs(a) do
    local key = path.."."..(type(k)=="number" and "#" or tostring(k))
    local bv = type(b)=="table" and b[k] or nil
    if type(v)=="table" then walk(v,bv,key)
    elseif type(v)=="string" and v:find("[\128-\255]") then
      local s=stats[key] or {n=0,en=0,enascii=0,same=0} stats[key]=s s.n=s.n+1
      if type(bv)=="string" then s.en=s.en+1 if not bv:find("[\128-\255]") then s.enascii=s.enascii+1 end if bv==v then s.same=s.same+1 end end
    end
  end
end
for name,v in pairs(kr) do if type(v)=="table" then
  -- top level entries: collapse key to *
  for k,e in pairs(v) do local bv=type(rawget(en,name))=="table" and rawget(en,name)[k] or nil
    if type(e)=="table" then walk(e,bv,name..".*") elseif type(e)=="string" and e:find("[\128-\255]") then
      local key=name..".*" local s=stats[key] or {n=0,en=0,enascii=0,same=0} stats[key]=s s.n=s.n+1
      if type(bv)=="string" then s.en=s.en+1 if not bv:find("[\128-\255]") then s.enascii=s.enascii+1 end if bv==e then s.same=s.same+1 end end end end
end end
local ks={} for k in pairs(stats) do ks[#ks+1]=k end table.sort(ks)
for _,k in ipairs(ks) do local s=stats[k] print(string.format("%-50s korean=%-6d en-present=%-6d en-english=%-6d en-identical=%d",k,s.n,s.en,s.enascii,s.same)) end
