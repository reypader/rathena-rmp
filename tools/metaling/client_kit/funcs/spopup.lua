function main()
	for ppID, PPDESC in pairs(popuptbl) do
		result, msg = AddMsg(ppID, PPDESC.uitype, PPDESC.textcolor)
		if not result then
			return false, msg
		end
		for k, v in pairs(PPDESC.Description) do
			result, msg = AddDesc(ppID, v)
			if not result then
				return false, msg
			end
		end
	end
	return true, "good"
end
