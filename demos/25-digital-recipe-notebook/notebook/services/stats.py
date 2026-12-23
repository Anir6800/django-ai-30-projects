"""Numbers for the dashboard."""
from collections import Counter

from notebook.models import ShoppingItem

from .shopping import word_key


def chart(pairs):
    return {"labels": [name for name, _ in pairs], "values": [total for _, total in pairs]}


def dashboard_stats(user):
    meals = user.planned_meals.select_related("recipe")
    dishes = Counter(meal.recipe.title for meal in meals)
    items = ShoppingItem.objects.filter(shopping_list__owner=user)
    names = {word_key(item.name): item.name for item in items}
    foods = Counter(word_key(item.name) for item in items)
    total, bought = items.count(), items.filter(done=True).count()
    return {
        "recipes": user.recipes.count(),
        "meals": meals.count(),
        "bought": round(100 * bought / total) if total else 0,
        "dish_chart": chart(dishes.most_common(6)),
        "food_chart": chart([(names[key], n) for key, n in foods.most_common(6)]),
    }
