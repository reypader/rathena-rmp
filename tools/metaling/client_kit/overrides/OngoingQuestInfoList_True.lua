-- Korean fragments left in ROenglishRE quest text (upstream 2026-11-07). { korean, english, expected matches }
return {
	-- Leftover Korean verb endings after a NAVI link ("go find/show to ..."); the English sentence already says it.
	{ "</NAVI>을 찾아가보me.", "</NAVI>.", 1 },        -- 5937
	{ "</NAVI>을 찾아가me.", "</NAVI>.", 1 },          -- 5973
	{ "</NAVI>에게 찾아가 보me.", "</NAVI>.", 1 },      -- 16528
	{ "</NAVI>에게 보여주me.", "</NAVI>.", 1 },         -- 17414
	{ "</ITEM> 10개를 and deliver", "</ITEM> and deliver", 1 },  -- 18100
	-- Brimir NPCs are named after Korean numbers; ROenglishRE uses Lee (이) and Sam (삼) elsewhere,
	-- but translated 일 literally as "Work". Use the same pattern: Il.
	{ "일과 대화", "Talk with Il", 1 },                 -- 8968 summary
	{ "<NAVI>[Work]<INFO>uknw_ruin,160,160", "<NAVI>[Il]<INFO>uknw_ruin,160,160", 3 },
	{ "<NAVI>[삼]<INFO>", "<NAVI>[Sam]<INFO>", 1 },     -- 8974
	{ "디나르와 대화", "Talk with Dinar", 1 },           -- 16555, matches "Talk with the Researcher"
	{ "Galstein에게", "Go to Galstein", 1 },            -- 17306, matches "Go to Bled Conceed"
	{ "<NAVI>[그곳]<INFO>", "<NAVI>[the lake]<INFO>", 1 },  -- 17366 ("that place"; summary is "Explore the Lake")
}
