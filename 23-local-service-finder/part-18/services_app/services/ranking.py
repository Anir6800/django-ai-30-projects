"""Gives every provider a score from 0 to 100: near and well rated is best."""

DISTANCE_POINTS = 60
RATING_POINTS = 40


def fair_rating(stars):
    """Adds three imaginary 3-star reviews, so one single 5-star review does not win."""
    return (sum(stars) + 3 * 3) / (len(stars) + 3)


def score(km, max_km, stars):
    near = DISTANCE_POINTS * (1 - km / max_km)
    good = RATING_POINTS * (fair_rating(stars) - 1) / 4  # 1 star = 0 points, 5 stars = 40
    return {"near_points": round(near), "rating_points": round(good),
            "score": round(near) + round(good)}


def rank(results, max_km):
    for result in results:
        result.update(score(result["km"], max_km, result["provider"].star_list()))
    return sorted(results, key=lambda result: (-result["score"], result["km"]))
