"""Runs one full check of a leaf photo and saves it."""
from plantcare.models import Checkup, Disease

from .ai import get_advice
from .leaf_colours import check_leaf
from .photos import open_photo


def run_checkup(leaf):
    with leaf.photo.open("rb") as file:
        result = check_leaf(open_photo(file))
    diseases = Disease.objects.visible_to(leaf.owner).filter(
        crop=leaf.crop, main_sign=result["sign"]
    )
    advice, source = get_advice(leaf, result, diseases)
    checkup = Checkup.objects.create(
        leaf=leaf, advice=advice, advice_source=source, **result
    )
    checkup.diseases.set(diseases)
    return checkup
