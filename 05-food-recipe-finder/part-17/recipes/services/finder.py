"""Compares the food you have with every recipe. No AI needed."""
import re

LEVEL = {"vegan": 0, "veg": 1, "egg": 2, "nonveg": 3}


def split_names(text):
    """Turns "Rice, Onions" or one name per line into ["rice", "onions"]."""
    parts = [part.split(" - ")[0].strip() for part in re.split(r"[,\n]", text.lower())]
    return [part for part in parts if part]


def build_index(ingredients):
    """Every name and other name points to its ingredient."""
    index = {}
    for food in ingredients:
        for name in [food.name] + split_names(food.aliases):
            index[name] = food
    return index


def find_food(name, index):
    # "onions" and "tomatoes" must also find onion and tomato.
    for form in (name, name.removesuffix("s"), name.removesuffix("es")):
        if form in index:
            return index[form]
    return None


def main_names(names, index):
    """Changes every other name to the main name: dahi becomes yogurt."""
    foods = {name: find_food(name, index) for name in names}
    return {food.name if food else name for name, food in foods.items()}


def reason_to_hide(recipe, names, index, diet, allergies):
    foods = [find_food(name, index) for name in names]
    known = [food for food in foods if food]
    level = max([LEVEL[recipe.diet]] + [LEVEL[food.diet] for food in known])
    if level > LEVEL[diet]:
        return "diet"
    if set(allergies) & {a for food in known for a in split_names(food.allergens)}:
        return "allergy"
    if allergies and len(known) < len(foods):
        return "unknown"  # we cannot check this recipe, so we do not show it
    return ""


def find_recipes(text, profile, recipes, ingredients, max_minutes=None):
    index = build_index(ingredients)
    typed = split_names(text)
    staples = main_names(split_names(profile.staples), index)
    have = main_names(typed, index) - staples
    results, hidden = [], {"diet": 0, "allergy": 0, "unknown": 0}
    for recipe in recipes:
        names = [line.split(" - ")[0].strip().lower() for line in recipe.ingredient_lines()]
        need = main_names(names, index) - staples
        found = need & have
        if not found or (max_minutes and recipe.minutes > max_minutes):
            continue
        reason = reason_to_hide(recipe, names, index, profile.diet, profile.allergies)
        if reason:
            hidden[reason] += 1
            continue
        results.append({
            "id": recipe.pk, "title": recipe.title, "minutes": recipe.minutes,
            "score": round(100 * len(found) / len(need)),
            "have": sorted(found), "missing": sorted(need - have),
        })
    results.sort(key=lambda r: (-r["score"], len(r["missing"]), r["minutes"]))
    not_known = [name for name in typed if not find_food(name, index)]
    return {"results": results[:8], "hidden": hidden, "not_known": not_known}
