"""One full search for a leaf photo. The result is saved."""
from plantid.models import Identification, Match, Plant

from .ai import get_opinion
from .identify import find_matches, get_confidence
from .leaf_colour import read_colour
from .photos import open_photo


def run_identification(leaf):
    with leaf.photo.open("rb") as file:
        colour = read_colour(open_photo(file))
    answers = {
        "leaf_shape": leaf.leaf_shape, "leaf_edge": leaf.leaf_edge,
        "leaf_size": leaf.leaf_size, "leaf_smell": leaf.leaf_smell, "leaf_colour": colour,
    }
    matches = find_matches(answers, Plant.objects.visible_to(leaf.owner))
    opinion, source = get_opinion(leaf, matches)
    result = Identification.objects.create(
        leaf=leaf, leaf_colour=colour, confidence=get_confidence(matches),
        opinion=opinion, opinion_source=source,
    )
    for match in matches:
        Match.objects.create(result=result, **match)
    return result
