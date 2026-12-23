"""Sample ingredients and recipes. Recipes are simple home versions written for this project."""

# One ingredient per line: name | category | diet | allergens | other names
INGREDIENTS = """
rice | grain | vegan | | basmati, cooked rice, chawal
poha | grain | vegan | | flattened rice
rava | grain | vegan | gluten | suji, semolina
wheat flour | grain | vegan | gluten | atta
maida | grain | vegan | gluten | all purpose flour
bread | grain | vegan | gluten | bread slices, pav
pasta | grain | vegan | gluten | macaroni, penne
noodles | grain | vegan | gluten | hakka noodles
oats | grain | vegan | gluten | rolled oats
besan | grain | vegan | | gram flour, chickpea flour
moong dal | protein | vegan | | moong, yellow dal
toor dal | protein | vegan | | arhar dal, tur dal
chickpeas | protein | vegan | | chana, chole, kabuli chana
rajma | protein | vegan | | kidney beans
tofu | protein | vegan | soy | bean curd
soy chunks | protein | vegan | soy | meal maker
paneer | protein | veg | dairy | cottage cheese
egg | protein | egg | egg | eggs, anda
chicken | protein | nonveg | | chicken breast
fish | protein | nonveg | fish | rohu, pomfret
prawns | protein | nonveg | shellfish | shrimp
onion | vegetable | vegan | | pyaz
tomato | vegetable | vegan | | tamatar
potato | vegetable | vegan | | aloo
capsicum | vegetable | vegan | | bell pepper, shimla mirch
carrot | vegetable | vegan | | gajar
peas | vegetable | vegan | | green peas, matar
spinach | vegetable | vegan | | palak
cauliflower | vegetable | vegan | | gobi
cabbage | vegetable | vegan | | patta gobi
beans | vegetable | vegan | | french beans, green beans
cucumber | vegetable | vegan | | kheera
mushroom | vegetable | vegan | |
corn | vegetable | vegan | | sweet corn, makai
ginger | spice | vegan | | adrak
garlic | spice | vegan | | lahsun
green chilli | spice | vegan | | chilli, mirchi, green chillies, chillies
coriander | spice | vegan | | dhania, coriander leaves
curry leaves | spice | vegan | | kadi patta
cumin | spice | vegan | | jeera
mustard seeds | spice | vegan | mustard | rai, mustard
turmeric | spice | vegan | | haldi
garam masala | spice | vegan | |
soy sauce | spice | vegan | soy, gluten |
salt | staple | vegan | | namak
water | staple | vegan | |
oil | staple | vegan | | cooking oil, sunflower oil
sugar | staple | vegan | | cheeni
lemon | fruit | vegan | | nimbu, lemon juice
banana | fruit | vegan | | kela
mango | fruit | vegan | | aam
coconut | fruit | vegan | | grated coconut, nariyal
milk | dairy | veg | dairy | doodh
yogurt | dairy | veg | dairy | curd, dahi
butter | dairy | veg | dairy | makhan
ghee | dairy | veg | dairy |
cheese | dairy | veg | dairy | cheese slice
honey | other | veg | | shahad
peanuts | nuts | vegan | peanut | groundnut, moongphali
cashews | nuts | vegan | tree nuts | kaju
"""

# title, diet, minutes, servings, ingredients, steps
RECIPES = [
    ("Vegetable Pulao", "vegan", 30, 3,
     "rice - 1 cup; onion - 1; carrot - 1; peas - half cup; ginger - 1 small piece; cumin - 1 tsp; oil - 2 tbsp; salt; water - 2 cups",
     "Wash the rice and keep it aside.; Heat oil and add cumin, onion and ginger.; Add the carrot and peas and cook for 3 minutes.; Add rice, water and salt. Cover and cook until the rice is soft."),
    ("Dal Tadka", "vegan", 35, 3,
     "toor dal - 1 cup; onion - 1; tomato - 1; garlic - 4 pieces; cumin - 1 tsp; turmeric - half tsp; oil - 1 tbsp; salt; water - 3 cups",
     "Pressure cook the dal with turmeric and water until soft.; Heat oil and add cumin and garlic.; Add onion and tomato and cook until soft.; Mix with the dal, add salt and boil for 5 minutes."),
    ("Kanda Poha", "vegan", 20, 2,
     "poha - 2 cups; onion - 1; peanuts - 2 tbsp; mustard seeds - 1 tsp; green chilli - 1; curry leaves - 6; turmeric - half tsp; lemon - half; oil - 1 tbsp; salt",
     "Wash the poha and let the water drain.; Fry the peanuts in oil and keep them aside.; Add mustard seeds, curry leaves, chilli and onion.; Add turmeric, salt and poha. Mix gently for 3 minutes.; Add peanuts and lemon juice."),
    ("Paneer Bhurji", "veg", 20, 2,
     "paneer - 200 g; onion - 1; tomato - 1; capsicum - half; green chilli - 1; turmeric - half tsp; oil - 1 tbsp; salt",
     "Crumble the paneer with your hands.; Cook onion, chilli and capsicum in oil.; Add tomato, turmeric and salt and cook until soft.; Add the paneer and mix for 3 minutes."),
    ("Masala Omelette", "egg", 10, 1,
     "egg - 2; onion - half; tomato - half; green chilli - 1; coriander - 1 tbsp; oil - 1 tsp; salt",
     "Beat the eggs with salt.; Add chopped onion, tomato, chilli and coriander.; Pour into a hot oiled pan.; Cook both sides until the egg is fully set."),
    ("Home Style Chicken Curry", "nonveg", 45, 4,
     "chicken - 500 g; onion - 2; tomato - 2; ginger - 1 piece; garlic - 6 pieces; garam masala - 1 tsp; turmeric - half tsp; oil - 3 tbsp; salt; water - 1 cup",
     "Cook the onion in oil until brown.; Add ginger, garlic and tomato and cook until soft.; Add chicken, turmeric and salt and mix for 5 minutes.; Add water, cover and cook until the chicken is fully done with no pink inside.; Add garam masala."),
    ("Lemon Rice", "vegan", 15, 2,
     "rice - 2 cups cooked; lemon - 1; peanuts - 2 tbsp; mustard seeds - 1 tsp; curry leaves - 8; turmeric - half tsp; oil - 1 tbsp; salt",
     "Heat oil and fry the peanuts.; Add mustard seeds, curry leaves and turmeric.; Add the cooked rice and salt and mix.; Turn off the heat and add lemon juice."),
    ("Curd Rice", "veg", 10, 2,
     "rice - 2 cups cooked; yogurt - 1 cup; ginger - 1 small piece; mustard seeds - 1 tsp; curry leaves - 6; oil - 1 tsp; salt",
     "Mix the cooled rice, yogurt, ginger and salt.; Heat oil and add mustard seeds and curry leaves.; Pour it over the rice and mix."),
    ("Rava Upma", "vegan", 20, 2,
     "rava - 1 cup; onion - 1; carrot - half; mustard seeds - 1 tsp; curry leaves - 6; green chilli - 1; oil - 2 tbsp; salt; water - 2 cups",
     "Roast the rava on low heat and keep it aside.; Heat oil and add mustard seeds, curry leaves, chilli, onion and carrot.; Add water and salt and let it boil.; Add rava slowly while mixing. Cover for 3 minutes."),
    ("Chana Masala", "vegan", 40, 3,
     "chickpeas - 2 cups boiled; onion - 2; tomato - 2; ginger - 1 piece; garlic - 4 pieces; cumin - 1 tsp; garam masala - 1 tsp; oil - 2 tbsp; salt; water - 1 cup",
     "Cook cumin and onion in oil until brown.; Add ginger, garlic and tomato and cook until soft.; Add chickpeas, garam masala, salt and water.; Cook for 15 minutes and mash a few chickpeas to make it thick."),
    ("Palak Paneer", "veg", 35, 3,
     "spinach - 1 bunch; paneer - 200 g; onion - 1; garlic - 4 pieces; green chilli - 1; garam masala - half tsp; oil - 2 tbsp; salt; water",
     "Boil the spinach for 2 minutes, cool it and grind it.; Cook onion, garlic and chilli in oil.; Add the spinach and salt and cook for 5 minutes.; Add paneer cubes and garam masala."),
    ("Veg Hakka Noodles", "vegan", 25, 2,
     "noodles - 1 packet; cabbage - 1 cup; carrot - 1; capsicum - 1; garlic - 4 pieces; soy sauce - 1 tbsp; oil - 2 tbsp; salt; water",
     "Boil the noodles, drain them and add a little oil.; Cook garlic and vegetables on high heat for 3 minutes.; Add noodles, soy sauce and salt and mix well."),
    ("Besan Chilla", "vegan", 20, 2,
     "besan - 1 cup; onion - 1; tomato - 1; green chilli - 1; coriander - 1 tbsp; turmeric - a pinch; oil - 1 tbsp; salt; water - three quarter cup",
     "Mix besan, turmeric, salt and water without lumps.; Add the chopped vegetables.; Spread on a hot oiled pan.; Cook both sides until golden."),
    ("Mango Lassi", "veg", 5, 2,
     "mango - 1; yogurt - 1 cup; milk - half cup; sugar - 1 tbsp",
     "Cut the mango into pieces.; Blend everything until smooth.; Serve cold."),
]
