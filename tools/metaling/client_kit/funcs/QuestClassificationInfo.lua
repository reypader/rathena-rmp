function LoadQuestIconTooltip()
	for IconName,Tooltip in pairs(QuestIconTooltipTable) do
		AddQuestIconTooltip(IconName, Tooltip)
	end
end
function LoadQuestFilterInfo()
	for ID,Info in pairs(QuestFilterTable) do
		AddQuestFilterInfo(ID, Info.Tooltip, Info.QuestIcons)
	end
end
