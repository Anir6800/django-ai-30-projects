from common import Kit

COLOR = "#0369a1"
K = Kit(app="outfits", brand="Weather Wardrobe", e="item", E="Item", Model="ClothingItem", Form="ItemForm",
        es="items", Es="Items", an="an item", color=COLOR)
TEXT = {
    "name": "Weather-Based Outfit Recommender", "brand": "Weather Wardrobe", "app": "outfits",
    "headline": "What should I wear today?",
    "subline": "Choose your city and your plan. Get outfits that fit the heat, the cold and the rain.",
    "subline_short": "Get outfits that fit the weather.",
    "about_short": "Dress for the weather.",
    "about_long": "This app looks at the weather and at your clothes.\n   It puts together outfits and tells you why they fit.",
    "step1": "Add your clothes", "step1_text": "Type, colour and warmth.",
    "step2": "Choose city and occasion", "step2_text": "Office, college, party or more.",
    "step3_long": "Get outfits with reasons", "step3": "Get outfits", "step3_text": "See a score and the reasons.",
    "entity": "item", "form": "ItemForm", "jobs_word": "items",
    "color": COLOR, "color_dark": "#0c4a6e", "color_soft": "#f0f9ff", "color_border": "#bae6fd",
    "tests": "18 tests", "demo_steps": "sign up, add one item, plan an outfit for Mumbai, open the dashboard, open the API",
    "private_note": "A wardrobe and a city are personal data. Use sample clothes for a college demo.",
    "uploads_note": "SQLite data, including clothes and plans,",
    "more": {"dark teal": "dark blue", "light teal box": "light blue box", "add the link to your resume": "add the link to your CV"},
}
