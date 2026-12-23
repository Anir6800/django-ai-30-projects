"""Builds outfits and gives each one a score. No AI needed."""
from itertools import product

# The biggest number of points for each part.
WARMTH_POINTS, RAIN_POINTS, OCCASION_POINTS, COLOUR_POINTS = 40, 25, 25, 10
CALM = {"black", "white", "grey", "brown", "cream"}
GOOD_PAIRS = [{"blue", "yellow"}, {"blue", "red"}, {"green", "yellow"}, {"blue", "pink"}]


def needed_warmth(feels):
    """How much warmth should all clothes have together?"""
    for degrees, warmth in [(32, 2), (26, 3), (20, 4), (14, 6), (8, 8)]:
        if feels >= degrees:
            return warmth
    return 11


def warmth_part(clothes, feels):
    # Shoes do not change much, so we do not count them.
    total = sum(item.warmth for item in clothes if item.kind != "shoes")
    gap = total - needed_warmth(feels)
    points = max(0, WARMTH_POINTS - 8 * abs(gap))
    if abs(gap) <= 1:
        return points, f"Right warmth for {feels} degrees"
    return points, f"A little too {'warm' if gap > 0 else 'light'} for {feels} degrees"


def rain_part(clothes, umbrella):
    points, safe = 0, [item for item in clothes if item.rain_safe]
    if umbrella or any(item.kind == "outer" for item in safe):
        points += 15
    if any(item.kind == "shoes" for item in safe):
        points += 10
    names = [item.name for item in safe] + ([umbrella.name] if umbrella else [])
    reason = f"Good in the rain: {', '.join(names)}" if names else "Not good for rain"
    return points, reason


def occasion_part(clothes, occasion):
    fits = sum(occasion in item.occasion_list() for item in clothes)
    points = OCCASION_POINTS * fits / len(clothes)
    return points, f"{fits} of {len(clothes)} items fit {occasion}"


def colour_part(clothes):
    bright = {item.colour for item in clothes} - CALM
    if len(bright) <= 1:
        return COLOUR_POINTS, "The colours go well together"
    if bright in GOOD_PAIRS:
        return COLOUR_POINTS, f"{' and '.join(sorted(bright)).capitalize()} go well together"
    return 0, f"Many bright colours: {', '.join(sorted(bright))}"


def score_outfit(clothes, umbrella, weather, occasion):
    parts = [warmth_part(clothes, weather["feels"]), occasion_part(clothes, occasion),
             colour_part(clothes)]
    possible = WARMTH_POINTS + OCCASION_POINTS + COLOUR_POINTS
    if weather["rain"] >= 50:  # rain counts only when it is likely
        parts.insert(1, rain_part(clothes, umbrella))
        possible += RAIN_POINTS
    score = round(100 * sum(points for points, _ in parts) / possible)
    return score, [reason for _, reason in parts]


def make_outfits(items, weather, occasion, limit=3):
    """Tries the possible outfits and returns the best ones."""
    groups = {}
    for item in sorted(items, key=lambda item: occasion not in item.occasion_list()):
        group = groups.setdefault(item.kind, [])
        if len(group) < 12:  # more items would make the search slow
            group.append(item)
    bodies = list(product(groups.get("top", []), groups.get("bottom", [])))
    bodies += [(item,) for item in groups.get("onepiece", [])]
    umbrella = None
    if weather["rain"] >= 50:
        umbrella = next((item for item in groups.get("accessory", []) if item.rain_safe), None)
    results = []
    outers = [None] + groups.get("outer", [])
    for body, outer, shoes in product(bodies, outers, groups.get("shoes", [])):
        clothes = [*body, *([outer] if outer else []), shoes]
        score, reasons = score_outfit(clothes, umbrella, weather, occasion)
        results.append((score, clothes, reasons))
    results.sort(key=lambda result: (-result[0], len(result[1])))
    return choose_different(results, umbrella, limit)


def choose_different(results, umbrella, limit):
    """Every outfit starts with another top or one-piece, so the user sees real choices."""
    outfits, used = [], set()
    for score, clothes, reasons in results:
        if len(outfits) < limit and clothes[0] not in used:
            used.add(clothes[0])
            items = [*clothes, *([umbrella] if umbrella else [])]
            outfits.append({
                "score": score, "reasons": reasons,
                "items": [{"id": i.pk, "name": i.name, "colour": i.colour} for i in items],
            })
    return outfits
