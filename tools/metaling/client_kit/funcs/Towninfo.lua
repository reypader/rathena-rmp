function main()
	for mapName,info in pairs(mapNPCInfoTable) do
		for k,v in pairs(info) do
			result, msg = AddTownInfo(mapName, v.name, v.X, v.Y, v.TYPE )
			if not result then
				return false, msg
			end
		end
	end
	return true, "good"
end
