-- gen50.lua KR50 EN OUT : write EN SetupMSG restricted to keys in KR 5.0 file (Lua 5.0 compatible)
dofile(arg[1]) local kr=SetupMSG SetupMSG=nil dofile(arg[2])
local ks={} for k in pairs(kr) do table.insert(ks,k) end table.sort(ks)
local f=io.open(arg[3],"w")
f:write("-- Lua 5.0 variant (legacy System\\MsgString.lub): same text, only the keys the Korean 5.0 file has.\nSetupMSG = {\n")
for _,k in ipairs(ks) do assert(SetupMSG[k], "no EN text for "..k) f:write(string.format("\t%s = %q,\n",k,SetupMSG[k])) end
f:write("}\n") f:close() print("keys written:", table.getn(ks))
