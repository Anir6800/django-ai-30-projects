"""Does the full job: weather, outfits, tip and saving."""
from outfits.models import ClothingItem, Plan

from .ai import get_tip
from .stylist import make_outfits
from .weather import get_weather


def make_plan(user, city, occasion, source="live", only_mine=False):
    items = ClothingItem.objects.visible_to(user)
    if only_mine:
        items = items.filter(owner=user)
    weather = get_weather(city, source)
    outfits = make_outfits(items, weather, occasion)
    tip, tip_source = get_tip(outfits, weather, occasion)
    return Plan.objects.create(
        owner=user, city=city, occasion=occasion, only_mine=only_mine,
        weather=weather, outfits=outfits, tip=tip, tip_source=tip_source,
    )
