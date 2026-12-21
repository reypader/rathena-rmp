-- usage: lua globals.lua file ; prints globals defined and top-level table sizes
local f = arg[1]
local env = setmetatable({}, {__index=_G})
local chunk, err = loadfile(f)
if not chunk then print("LOAD ERROR", err) return end
setfenv(chunk, env)
local ok, e = pcall(chunk)
if not ok then print("RUN ERROR", e) end
local names = {}
for k in pairs(env) do names[#names+1]=k end
table.sort(names)
for _,k in ipairs(names) do
  local v = env[k]; local n = ""
  if type(v)=="table" then local c=0 for _ in pairs(v) do c=c+1 end n=" entries="..c end
  print(k, type(v)..n)
end
