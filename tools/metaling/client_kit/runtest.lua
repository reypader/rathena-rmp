-- runtest.lua FILE : executes file + its entry functions with stub client API; prints call counts and korean-string args
local f = arg[1]
local calls, kor, total = {}, 0, 0
local env = setmetatable({}, {__index = function(t, k)
  if _G[k] ~= nil then return _G[k] end
  if type(k) == "string" and k:match("^[A-Z]") then
    return function(...) calls[k] = (calls[k] or 0) + 1
      for i = 1, select("#", ...) do local a = select(i, ...)
        if type(a) == "string" then total = total + 1 if a:find("[\128-\255]") then kor = kor + 1 end end end
      return true end
  end
end})
local c = assert(loadfile(f)); setfenv(c, env); assert(pcall(c))
local entry = {}
for _, n in ipairs({"main", "main_server", "LoadQuestIconTooltip", "LoadQuestFilterInfo"}) do
  local fn = rawget(env, n)
  if type(fn) == "function" then local ok, r1, r2 = pcall(fn); entry[#entry+1] = n .. "=" .. (ok and tostring(r1) or ("ERROR " .. tostring(r1))) end
end
local ks = {} for k, v in pairs(calls) do ks[#ks+1] = k .. ":" .. v end table.sort(ks)
print(table.concat(entry, " "), "| " .. table.concat(ks, " "), string.format("| string args %d, with korean %d", total, kor))
