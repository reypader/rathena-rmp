-- Korean left inside ROenglishRE's English tipbox text. { korean, english, expected matches }
-- Quest / job-quest names are taken from the linked tip's English title; item names from itemInfo.
return {
	{ "<ITEM>날고싶은 엔젤링<INFO>", "<ITEM>[Flapping Angelring]<INFO>", 1 },         -- item 5334
	{ "모스코비아의 악몽", "The Nightmare of Moscovia", 1 },                            -- tip 4183
	{ "빗자루와 무쇠 솥, 그리고 할머니", "A broom, an iron pot and a grandmother", 1 },  -- tip 4184
	{ "그 녀석과 눈 마주칠 수 없다", "Can't Look Into His Eyes", 1 },                   -- tip 10038
	{ "똠양꿍", "Tom Yum Goong", 1 },                                                  -- tip 10048
	{ "무지개를 가진 새", "Bird with a Rainbow", 1 },                                   -- tip 4181
	{ "머리가 없는 말", "Headless Horse", 1 },                                          -- tip 4182
	{ "로그-클로즈 컴파인", "Rogue - Close Confine", 1 },                               -- tip 9023
	{ "세이지-엘리멘탈 체인지, 엘리멘탈 컨버터", "Sage - Create Elemental Converter, Elemental Change", 1 }, -- tip 9027
	{ "Merchant계열-카트체인지2", "Merchant - Change Cart 2", 1 },                      -- tip 9030
	{ "</ITEM> 15개,", "</ITEM> x15,", 1 },
	{ "[레이지]", "[Lair of the Serpent]", 1 },  -- NPC name unknown in English; English quest text names this spot (jor_nest 36,274) so
	{ "[이리나]", "[Irina]", 1 },                -- named in the same tip's English text
	{ "[체다]", "[Cheddar]", 1 },                -- Rachel farmer; literal translation, no official English name found
	{ "쓰임새가 다양한 낡은 마법진을 모아 가져오면, Thanatos Tower의 아브릴이 충분한 보상을 제공할 것입니다.",
	  "Collect Old Magic Circles, which have many uses, and bring them to Abril in Thanatos Tower for a generous reward.", 1 },
	-- Title search keywords (after '#'):
	{ "반창고", "Bandage", 1 },               -- item 5063
	{ "꽃 머리핀", "Flower Hairpin", 1 },     -- item 5061
	{ "#프론테라#지하#수로#20#30#40#황금#도둑벌레", "#Prontera#Underground#Culvert#20#30#40#Golden#Thief Bug", 1 },
	{ "#로스트밸리#회랑#바이오스피어", "#Lost Valley#Corridor#Biosphere", 1 },
	{ "#뒤틀린#미지의#", "#Twisted#Unknown#", 1 },
}
