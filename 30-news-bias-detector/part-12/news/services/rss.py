"""Reads stories from the text of an RSS feed. It never opens the internet."""
import html
import xml.etree.ElementTree as ET

from django.utils.html import strip_tags

MAX_ITEMS = 10
MIN_WORDS = 20


class FeedError(Exception):
    """A problem we can explain to the user."""


def read_feed(text):
    """Returns a list of stories: title, source name and text."""
    # DOCTYPE and ENTITY can make a small file grow very big, so we refuse them.
    if "<!DOCTYPE" in text.upper() or "<!ENTITY" in text.upper():
        raise FeedError("This feed contains a DOCTYPE, which we do not accept.")
    try:
        root = ET.fromstring(text.strip())
    except (ET.ParseError, ValueError, LookupError) as error:
        raise FeedError("This is not correct XML. Copy the full text of the feed.") from error
    source = clean(root.findtext("channel/title", "")) or "RSS feed"
    stories = []
    for item in root.findall("channel/item")[:MAX_ITEMS]:
        title = clean(item.findtext("title", ""))
        body = clean(item.findtext("description", ""))
        if title and len(body.split()) >= MIN_WORDS:
            stories.append({
                "title": title[:200], "source_name": source[:80], "text": body[:20000],
            })
    if not stories:
        raise FeedError(f"No story with {MIN_WORDS} or more words was found.")
    return stories


def clean(text):
    """Feeds often have HTML inside. We keep only the words."""
    return " ".join(html.unescape(strip_tags(html.unescape(text or ""))).split())
