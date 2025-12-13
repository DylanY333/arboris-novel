DEFAULT_MATERIAL_CATEGORIES = [
    {
        "name": "靈感鉤子",
        "slug": "inspiration_hooks",
        "description": "Seed／Hook 類素材，紀錄一句靈感、情節鉤子或場景火花，方便 Inspiration Engine 快速引用。",
        "sort_order": 5,
    },
    {
        "name": "世界觀設定",
        "slug": "worldbuilding",
        "description": "文明、規則、能源、宗教與時序等宏觀設定，對應 ResourceBinder 的 world_rules 區塊。",
        "sort_order": 10,
        "children": [
            {
                "name": "地理與建築",
                "slug": "world_geography",
                "description": "地形、城市、地標、建築群的用途與文化描寫鉤子。",
                "sort_order": 11,
            },
            {
                "name": "勢力與階級",
                "slug": "factions_hierarchy",
                "description": "陣營、組織、階級、權力結構與衝突關係。",
                "sort_order": 12,
            },
        ],
    },
    {
        "name": "角色譜",
        "slug": "character_lore",
        "description": "角色前史、核心動機、弧線、關鍵事件，供 Writer/ResourceBinder 選角。",
        "sort_order": 20,
    },
    {
        "name": "技能與階級樹",
        "slug": "skill_trees",
        "description": "功法／技能／系統權能的等級、代價、相剋矩陣與解鎖條件。",
        "sort_order": 25,
    },
    {
        "name": "道具與神器",
        "slug": "artifacts",
        "description": "武器、道具、神器、載具等特殊物件，包含限制、代價、傳說。",
        "sort_order": 30,
    },
    {
        "name": "寫作風格",
        "slug": "writing_styles",
        "description": "風格卡、語氣、比喻模板、節奏指令，供提示詞與 Writer 人格調用。",
        "sort_order": 40,
    },
    {
        "name": "金句語料",
        "slug": "quote_bank",
        "description": "經典台詞、金句、段落語料，支持金句注入與 Tone 模板。",
        "sort_order": 50,
    },
    {
        "name": "小說商業化經驗",
        "slug": "commercial_playbooks",
        "description": "拆書心得、商業套路、類型市場分析，作為 AI 規劃小說的參考素材。",
        "sort_order": 60,
    },
]
