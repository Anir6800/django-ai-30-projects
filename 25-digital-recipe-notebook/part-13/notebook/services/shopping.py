"""Adds the ingredients of all planned meals into one shopping list."""
from math import ceil

# Every unit has a kind and a size. We count weight in g and volume in ml.
UNITS = {
    "g": ("weight", 1), "kg": ("weight", 1000),
    "ml": ("volume", 1), "tsp": ("volume", 5), "tbsp": ("volume", 15),
    "cup": ("volume", 240), "l": ("volume", 1000),
    "piece": ("count", 1),
}


def word_key(name):
    """Onion and onions, tomato and tomatoes get the same key."""
    return name.strip().lower().removesuffix("s").removesuffix("e")


def combine(meals):
    totals = {}
    for meal in meals:
        for item in meal.recipe.ingredients.all():
            kind, size = UNITS[item.unit]
            amount = item.amount * size * meal.servings / meal.recipe.servings
            key = (word_key(item.name), kind)
            row = totals.setdefault(key, {"name": item.name, "total": 0, "recipes": []})
            row["total"] += amount
            if meal.recipe.title not in row["recipes"]:
                row["recipes"].append(meal.recipe.title)
    rows = [
        {"name": row["name"], "amount": show_amount(row["total"], kind), "recipes": row["recipes"]}
        for (_, kind), row in totals.items()
    ]
    return sorted(rows, key=lambda row: row["name"].lower())


def show_amount(total, kind):
    """Changes g, ml or pieces into an amount that is easy to buy or measure."""
    if kind == "count":
        return str(ceil(total))  # nobody can buy half an onion
    if kind == "weight":
        return f"{nice(total / 1000)} kg" if total >= 1000 else f"{ceil(total)} g"
    if total >= 60:
        return f"{nice(total / 240)} cup ({ceil(total)} ml)"
    if total >= 15:
        return f"{nice(total / 15)} tbsp"
    return f"{nice(total / 5)} tsp"


def nice(number):
    """Rounds up to the next quarter: 0.44 becomes 0.5."""
    return f"{ceil(round(float(number) * 4, 4)) / 4:g}"
