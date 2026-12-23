"""Makes one full set of suggestions and saves it."""
from captions.models import Suggestion

from .ai import suggest
from .photo_facts import read_photo
from .photos import open_photo


def make_suggestion(post):
    with post.photo.open("rb") as file:
        facts = read_photo(open_photo(file))
    captions, hashtags, source = suggest(post, facts)
    return Suggestion.objects.create(
        post=post, mood=post.mood, facts=facts,
        captions=captions, hashtags=hashtags, source=source,
    )


def use_caption(suggestion, number):
    """Copies caption 0, 1 or 2 and the hashtags into the post."""
    post = suggestion.post
    post.caption = suggestion.captions[number]
    post.hashtags = " ".join(suggestion.hashtags)
    post.save(update_fields=["caption", "hashtags"])
    return post
