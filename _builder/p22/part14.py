from common import AI_CONCEPTS, AI_CORE, AI_MISTAKES, PHOTO_PART, ai_build, ai_settings, lesson
from text import P

T = "market/templates/market/"

def code(o):
    V = "market/views.py"
    ai_settings(o)
    o.write("market/services/ai.py", '''
"""Writes a product description with Gemini, with a demo mode that needs no key."""
import base64
import logging

import requests
from django.conf import settings

logger = logging.getLogger(__name__)
API_URL = "https://generativelanguage.googleapis.com/v1beta/interactions"


def write_description(product):
    """Returns (text, source). Source is "gemini" or "demo"."""
    if settings.GEMINI_API_KEY:
        try:
            parts = [{"type": "text", "text": build_prompt(product)}]
            photo = product.photos.first()
            if photo:
                parts.append(photo_part(photo.photo))
            return ask_gemini(parts)[:1000], "gemini"
        except (requests.RequestException, ValueError, OSError) as error:
            # Log only the error type, so private data never reaches the logs.
            logger.warning("Gemini failed: %s", type(error).__name__)
    return demo_description(product), "demo"


def product_facts(product):
    """Only facts for the public page. The contact and the seller name are not here."""
    age = f"{product.age_years} years" if product.age_years else "less than 1 year"
    return {
        "Item": product.title,
        "Category": product.category.name,
        "Condition": product.get_condition_display(),
        "Age": age,
        "Price when new": f"Rs {product.original_price}",
        "Pick up in": product.area,
    }


def build_prompt(product):
    lines = [f"{name}: {value}" for name, value in product_facts(product).items()]
    return (
        "Write an honest description for a second-hand item in simple English. "
        "Use 3 to 5 short sentences and no Markdown. "
        "Use only these facts and what you see in the photo. "
        "Do not invent a brand, bill or warranty. Mention damage that you see.\\n"
        + "\\n".join(lines)
    )


def demo_description(product):
    """No AI here: ready sentences filled with the facts of the product."""
    conditions = {"new": "It looks nearly new.", "good": "It is in good condition.",
                  "used": "It was used a lot, so the price is low."}
    facts = product_facts(product)
    return (
        f"{product.title} for sale. {conditions[product.condition]} "
        f"Age: {facts['Age']}. The price when new was {facts['Price when new']}. "
        f"You can check it before you buy. Pick up in {product.area}."
    )
''' + PHOTO_PART + AI_CORE)
    o.replace(V, "from .services.fair_price", "from .services.ai import write_description\nfrom .services.fair_price")
    o.append(V, '''

@login_required
@require_POST
def product_describe(request, pk):
    """Shows a new description in the edit form. Nothing is saved yet."""
    product = get_object_or_404(Product, pk=pk, owner=request.user)
    text, source = write_description(product)
    form = ProductForm(instance=product, initial={"description": text})
    context = {"product": product, "form": form, "source": source}
    return render(request, "market/describe.html", context)
''')
    o.replace("market/urls.py", '''name="product_photos"),
''', '''name="product_photos"),
    path("products/<int:pk>/describe/", views.product_describe, name="product_describe"),
''')
    o.write(T + "describe.html", '''
{% extends "market/base.html" %}

{% block title %}New description | Campus Bazaar{% endblock %}

{% block content %}
<div class="row justify-content-center">
  <div class="col-lg-8">
    <h1 class="h3">New description
      <span class="badge text-bg-light border fs-6">
        {% if source == "gemini" %}Written by Gemini AI{% else %}Demo mode{% endif %}
      </span>
    </h1>
    <form method="post" action="{% url 'product_update' product.pk %}" class="card card-body">
      {% csrf_token %}
      <p>Read the text, correct it and save. {% if source == "gemini" %}AI can make mistakes.{% endif %}
        You are responsible for what you sell.</p>
      <label class="form-label fw-semibold" for="{{ form.description.id_for_label }}">Description</label>
      {{ form.description }}
      {% for field in form %}{% if field.name != "description" %}{{ field.as_hidden }}{% endif %}{% endfor %}
      <div class="mt-3">
        <button class="btn btn-brand" type="submit">Save description</button>
        <a class="btn btn-outline-secondary" href="{% url 'product_detail' product.pk %}">Cancel</a>
      </div>
    </form>
  </div>
</div>
{% endblock %}
''')
    o.replace(T + "product_detail.html", '''    <a class="btn btn-outline-secondary btn-sm" href="{% url 'product_photos' product.pk %}">Photos</a>
''', '''    <form method="post" action="{% url 'product_describe' product.pk %}" class="mb-3">
      {% csrf_token %}
      <button class="btn btn-brand btn-sm" type="submit">Write a description for me</button>
      <div class="form-text">With a Gemini key, this sends the first photo and the public details to Google. Demo mode sends nothing.</div>
    </form>
    <a class="btn btn-outline-secondary btn-sm" href="{% url 'product_photos' product.pk %}">Photos</a>
''')

LESSON = lesson(
    title="Descriptions from Gemini AI",
    goal="Let Gemini write an honest description from the facts and the photo, and use our own sentences when there is no key or internet.",
    outcomes=["Send text and a photo to an AI API", "Handle errors with a fallback", "Let the user check the AI text before saving"],
    analogy="Gemini is like a helper who writes the first draft of a letter. You read it, correct it and sign it. The letter is yours, so you are responsible.",
    concepts=AI_CONCEPTS,
    code=[("market/services/ai.py", "def write_description", 14, "Try Gemini, then demo", ["The photo is added only when there is one.", "No key, no internet or a missing file all end in demo mode."]),
          ("market/services/ai.py", "def build_prompt", 9, "Ask for honest text", ["The AI gets only public facts, never the contact.", "It must not invent a brand, bill or warranty."]),
          ("market/views.py", "    form = ProductForm(instance=product, initial", 1, "Nothing is saved yet", ["`initial` puts the new text into the edit form.", "The seller reads it first and then clicks Save."])],
    open="http://127.0.0.1:8000/products/mine/",
    build=ai_build(P, "Write the `product_describe` view and `describe.html`."),
    expected=["Without a key: our own sentences with a Demo mode badge", "With a key: a new text about the real photo with a Written by Gemini AI badge", "The old description stays until you click Save description"],
    mistakes=AI_MISTAKES,
    task=["Create a .env file and read it in settings.", "Send the public facts and the first photo to Gemini.", "Write a demo description from the same facts.", "Show the text to the seller before it is saved."],
    done=["The page works without a key", ".env is listed in .gitignore", "The contact is never sent to the AI"],
    extra="Let the seller choose the language of the description, for example Hindi or Marathi.",
    quiz=[("Why is the key in .env?", "To keep it out of the code and GitHub."),
          ("Why does the seller read the text before saving?", "The AI can be wrong, and the buyer trusts the description."),
          ("Which data do we never send to the AI?", "The contact and the name of the seller.")])
