from django.contrib.auth.models import User
from recipes.models import FoodProfile, Recipe
from recipes.services.search import run_search

user = User.objects.create_user("demo", password="demo-pass-123")
FoodProfile.objects.create(owner=user, diet="egg", allergies=["shellfish"], staples="salt, water, oil, turmeric")
Recipe.objects.create(owner=user, title="My Quick Egg Rice (sample)", diet="egg", minutes=15, servings=1,
    ingredients="rice - 1 cup cooked\negg - 2\nonion - 1\nsoy sauce - 1 tsp\noil - 1 tbsp\nsalt",
    steps="Cook the onion in oil.\nAdd the eggs and cook until fully set.\nAdd rice, soy sauce and salt and mix.")
for text in ["rice, onion", "egg, onion, tomato", "besan, onion, tomato, green chilli", "paneer, onion, tomato, spinach, garlic", "rice, onions, carrot, peas, dahi, ginger"]:
    run_search(user, text)
