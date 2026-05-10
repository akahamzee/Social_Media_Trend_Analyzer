"""
Shared content data for generating realistic social media posts.
Contains specific hashtags and entity lists for various domains.
"""

HASHTAGS = {
    'movies': [
        "#AvengersSecretWars", "#Oppenheimer", "#Barbie", "#DunePartTwo", "#SpiderManAcrossTheSpiderVerse",
        "#TheBatman", "#JokerFolieADeux", "#MissionImpossible", "#Deadpool3", "#GuardiansOfTheGalaxy",
        "#AvatarTheWayOfWater", "#BlackPanther", "#TopGunMaverick", "#EverythingEverywhereAllAtOnce",
        "#Parasite", "#Inception", "#Interstellar", "#TheMatrix", "#LordOfTheRings", "#StarWars"
    ],
    'shows': [
        "#StrangerThings", "#TheLastOfUs", "#HouseOfTheDragon", "#Succession", "#TheBear",
        "#Euphoria", "#Wednesday", "#TheMandalorian", "#Andor", "#TedLasso",
        "#GameOfThrones", "#BreakingBad", "#BetterCallSaul", "#TheCrown", "#BlackMirror",
        "#SquidGame", "#Bridgerton", "#TheWitcher", "#Yellowstone", "#Severance"
    ],
    'music': [
        "#TaylorSwiftErasTour", "#BeyonceRenaissance", "#Drake", "#TheWeeknd", "#BadBunny",
        "#HarryStyles", "#BTS", "#Blackpink", "#KendrickLamar", "#TravisScott",
        "#Adele", "#JustinBieber", "#ArianaGrande", "#DuaLipa", "#BillieEilish",
        "#Coachella", "#Grammys", "#SpotifyWrapped", "#NewMusicFriday", "#KPop"
    ],
    'sports': [
        "#SuperBowl", "#WorldCup", "#NBAPlayoffs", "#UCL", "#PremierLeague",
        "#Formula1", "#Wimbledon", "#TheMasters", "#MarchMadness", "#Olympics",
        "#Lakers", "#ManCity", "#RealMadrid", "#Ferrari", "#RedBullRacing",
        "#LeBronJames", "#Messi", "#Ronaldo", "#Verstappen", "#SerenaWilliams"
    ],
    'tech': [
        "#ChatGPT", "#OpenAI", "#GenerativeAI", "#Python", "#JavaScript",
        "#Crypto", "#Bitcoin", "#Ethereum", "#Web3", "#Metaverse",
        "#AppleEvent", "#GoogleIO", "#Tesla", "#SpaceX", "#NVIDIA",
        "#CyberSecurity", "#DataScience", "#MachineLearning", "#CloudComputing", "#DevOps"
    ],
    'esports': [
        "#ValorantChampions", "#Worlds2024", "#CSGO", "#LeagueOfLegends", "#Dota2",
        "#Overwatch2", "#ApexLegends", "#Fortnite", "#CallOfDuty", "#Minecraft",
        "#Twitch", "#GamingSetup", "#PCMasterRace", "#SteamDeck", "#PlayStation5"
    ],
    'politics': [
        "#Election2024", "#ClimateCrisis", "#COP28", "#Inflation", "#Economy",
        "#HumanRights", "#Healthcare", "#Education", "#TaxReform", "#Immigration",
        "#UN", "#NATO", "#G20", "#Parliament", "#Congress",
        "#Democracy", "#Policy", "#Activism", "#SocialJustice", "#Vote"
    ],
    'food': [
        "#PizzaLover", "#SushiTime", "#TacoTuesday", "#VeganLife", "#BBQ",
        "#StreetFood", "#FineDining", "#DessertPorn", "#CoffeeAddict", "#Brunch",
        "#Homemade", "#Organic", "#GlutenFree", "#Keto", "#FoodBlogger",
        "#Starbucks", "#McDonalds", "#Chipotle", "#ItalianFood", "#MexicanFood"
    ],
    'fashion': [
        "#OOTD", "#Streetwear", "#MetGala", "#FashionWeek", "#Vintage",
        "#Sneakerhead", "#Nike", "#Adidas", "#Gucci", "#LouisVuitton",
        "#Zara", "#H&M", "#Thrifting", "#SustainableFashion", "#Luxury",
        "#Makeup", "#Skincare", "#BeautyHacks", "#Hairstyle", "#NailArt"
    ],
    'lifestyle': [
        "#TravelDiaries", "#FitnessMotivation", "#WellnessJourney", "#HomeDecor", "#SelfCare",
        "#MorningRoutine", "#VanLife", "#PlantParent", "#Mindfulness", "#WorkLifeBalance",
        "#StudyGram", "#DIYProjects", "#Minimalism", "#Photography", "#LifeHacks",
        "#HealthyHabits", "#SundayReset", "#Organization", "#Budgeting", "#DreamHome"
    ],
    'meme': [
        "#MemeOfTheDay", "#DankMemes", "#Relatable", "#FunnyVideos", "#Humor",
        "#TrendingMeme", "#ComedyGold", "#LOL", "#Viral", "#InternetCulture",
        "#WholesomeMemes", "#CatMemes", "#DogMemes", "#FailVideo", "#Sarcasm",
        "#Nostalgia", "#ClassicMeme", "#ReactionPics", "#TwitterQuotes", "#DailyLaugh"
    ]
}

# User Personas for skewed distribution
DOMAIN_USERS = {
    'fashion': [
        "fashion_icon_sarah", "streetwear_king", "vogue_daily", "style_with_me",
        "trendsetter_x", "vintage_vibes_only", "ootd_queen", "designer_dreams",
        "chic_happens", "wardrobe_wizard"
    ],
    'food': [
        "culinary_explorer", "chef_status", "foodie_adventures", "tasty_bites_sf",
        "baking_bad", "vegan_vibes_only", "coffee_snob_official", "sushi_lover_99",
        "grill_master_jay", "sweet_tooth_diary"
    ],
    'meme': [
        "dank_memer_420", "funny_bone_daily", "relatable_content_bot", "lol_factory",
        "meme_lord_supreme", "sarcasm_central", "laughing_out_loud", "internet_culture_stan",
        "viral_hits_only", "comedy_gold_mine"
    ],
    'lifestyle': [
        "zen_master_pete", "travel_bug_katie", "gaming_gladiator", "wellness_warrior",
        "bookworm_forever", "productivity_guru", "life_hacks_101", "wanderlust_souls",
        "fitness_freak_jim", "mindful_living"
    ],
    'entertainment': [
        "movie_buff_dude", "pop_culture_vulture", "music_critic_reviews", "cinema_sins_fan",
        "netflix_addict", "concert_junkie", "hollywood_insider", "binge_watcher_pro",
        "star_struck_daily", "chart_topper"
    ],
    'sports': [
        "sports_scout_network", "nba_highlights_hd", "soccer_mom_goals", "fitness_first_club",
        "touchdown_tommy", "home_run_hero", "ball_is_life_official", "olympic_dreamer",
        "gym_rat_chronicles", "stadium_vibes"
    ],
    'politics': [
        "civic_duty_monitor", "policy_wonk_update", "democracy_watch_now", "vote_smart_2024",
        "global_news_feed", "local_voice_activist", "campaign_trail_tracker", "political_junkie_tv",
        "freedom_fighter_x", "debate_club_pres"
    ],
    'tech': [
        "tech_guru_99", "code_ninja_xy", "gadget_review_hub", "ai_enthusiast_bot",
        "startup_founder_john", "crypto_king_official", "future_is_now_tech", "silicon_valley_insider",
        "python_dev_daily", "hardware_unboxed_fan"
    ]
}

# Generic users for fallback (unassigned traffic)
GENERAL_USERS = [
    "user_12345", "daily_poster", "random_thoughts_guy", "just_sharing",
    "social_media_fan", "observer_88", "anonymous_browser", "guest_user_22"
]
