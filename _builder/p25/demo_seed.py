from datetime import timedelta
from django.contrib.auth.models import User
from django.utils import timezone
from notebook.models import PlannedMeal, Recipe
from notebook.services.plan import week_plan, week_start
from notebook.services.shopping import save_list, save_ticks

user = User.objects.create_user("demo", password="demo-pass-123")
mine = Recipe.objects.create(owner=user, title="My Tomato Rice (sample)", meal="lunch", servings=2, minutes=25,
    steps="Cook onion and tomato in oil.\nAdd rice, salt and 2 cups of water.\nCover and cook until soft.")
for amount, unit, name in [("1", "cup", "rice"), ("3", "piece", "tomato"), ("1", "piece", "onion"), ("1", "tbsp", "oil"), ("0.5", "tsp", "salt")]:
    mine.ingredients.create(amount=amount, unit=unit, name=name)
start = week_start(timezone.localdate().isoformat())
plans = {-14: ["Dal Tadka", "Kanda Poha", "Vegetable Pulao"], -7: ["Vegetable Pulao", "Chana Masala", "Mango Lassi", "Dal Tadka"],
         0: ["Vegetable Pulao", "Dal Tadka", "Lemon Rice", "Rava Upma", "My Tomato Rice (sample)"], 7: ["Paneer Bhurji", "Dal Tadka", "Kanda Poha"], 14: ["Vegetable Pulao", "Chana Masala"]}
for shift, titles in plans.items():
    week = start + timedelta(days=shift)
    for n, title in enumerate(titles):
        recipe = Recipe.objects.get(title=title)
        PlannedMeal.objects.create(owner=user, date=week + timedelta(days=n), meal=recipe.meal, recipe=recipe, servings=4)
    if shift <= 0:
        saved = save_list(user, week_plan(user, week))
        ids = [str(i.pk) for i in saved.items.all()]
        save_ticks(saved, ids if shift < 0 else ids[:4])
