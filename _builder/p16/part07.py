from common import L7, list_detail
from text import K


def code(o):
    o = K.ops(o)
    list_detail(o, [("Add your clothes", "Type, colour and warmth."), ("Choose city and occasion", "Office, college, party or more."), ("Get outfits", "See a score and the reasons.")],
        card='''
        <h2 class="h5 mb-1"><span class="dot dot-{{ item.colour }}"></span> {{ item.name }}</h2>
        <p class="text-secondary mb-2">
          {{ item.get_kind_display }} | {{ item.get_colour_display }} | Warmth {{ item.warmth }} of 5
        </p>
''', detail='''
    <h1 class="h3"><span class="dot dot-{{ item.colour }}"></span> {{ item.name }}</h1>
    <p class="text-secondary">{{ item.get_kind_display }} | {{ item.get_colour_display }}</p>
    <p>Warmth: {{ item.get_warmth_display }}<br>
      Rain-safe: {{ item.rain_safe|yesno:"Yes,No" }}</p>
    <p>{% for name in item.occasion_list %}<span class="badge text-bg-light border me-1">{{ name }}</span>{% endfor %}</p>
''', heading="Wardrobe")
    o.replace("@T@item_list.html", "{% block title %}Items", "{% block title %}Wardrobe")
    o.replace("@T@home.html", "Browse items", "Open the wardrobe")
    o.replace("@T@base.html", ">Items</a>", ">Wardrobe</a>")
    o.replace("@T@item_detail.html", "Back to items", "Back to wardrobe")
    o.append("outfits/static/outfits/style.css", '''
/* A small circle in the colour of the item */
.dot { display: inline-block; width: .9rem; height: .9rem; border-radius: 50%; border: 1px solid #94a3b8; }
.dot-black { background: #111827; } .dot-white { background: #ffffff; } .dot-grey { background: #9ca3af; }
.dot-brown { background: #92400e; } .dot-cream { background: #fef3c7; } .dot-blue { background: #2563eb; }
.dot-green { background: #16a34a; } .dot-red { background: #dc2626; } .dot-pink { background: #f472b6; }
.dot-yellow { background: #facc15; }
''')


LESSON = K.lesson(L7,
    analogy="The list page is your open cupboard, where you see everything at once. The detail page is when you take one shirt out and look at its label. The number (pk) is printed on that label.",
    code=L7["code"][:2] + [("outfits/templates/outfits/item_detail.html", "<h1", 4, "Show one item", ["`get_colour_display` shows Blue, not the saved word blue.", "`yesno` changes True and False to words that people read.", "The dot gets its colour from a CSS class."])],
    build=["Write `item_list` and `item_detail` in `views.py`.", "Add two paths to `urls.py`.", "Create `item_list.html` and `item_detail.html`.", "Add colour dots in `style.css`.", "Add a Wardrobe link to the menu."],
    expected=["`/items/` shows 25 cards with colour dots", "Read more opens the item with warmth and occasions", "`/items/999/` shows Page not found"],
    task=["Create a page that lists all items from the database.", "Create a detail page for one item.", "Show a 404 when the item does not exist.", "Add a Wardrobe link to the menu."])
