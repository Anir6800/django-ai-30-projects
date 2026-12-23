import kit
from text import k

def code(o):
    o = k.ops(o)
    V = "pets/views.py"
    o.write("pets/services/tips.py", '''
"""Our own short care tips. The demo mode uses them, so no AI is needed."""

TOPICS = [("food", "Food and water"), ("cleaning", "Cleaning"),
          ("activity", "Play and activity"), ("safety", "Safety at home")]

VET_NOTE = (
    "This is general information, not advice from a vet. If your pet is ill, does not eat "
    "or acts in a strange way, call a vet."
)

TIPS = {
    ("dog", "food"): [
        "Give food that is made for dogs. Most adult dogs do well with two meals a day.",
        "Keep fresh water ready all day.",
        "Never give chocolate, grapes, raisins or onion. They are poisonous for dogs."],
    ("dog", "cleaning"): [
        "Brush the coat a few times a week.",
        "Use a shampoo for dogs, not one for people.",
        "Look at the ears, paws and nails once a week."],
    ("dog", "activity"): [
        "Go for a walk every day.",
        "In summer, walk early or late. A hot road can burn the paws.",
        "Short training games keep a dog busy and happy."],
    ("dog", "safety"): [
        "Never leave a dog in a parked car, not even for a few minutes.",
        "Put a name tag with your phone number on the collar.",
        "Keep medicines and cleaning products out of reach."],
    ("cat", "food"): [
        "Give food that is made for cats. Dog food does not have everything a cat needs.",
        "Milk upsets the stomach of many adult cats. Water is better.",
        "Never give onion, garlic or chocolate. They are poisonous for cats."],
    ("cat", "cleaning"): [
        "Clean the litter box every day.",
        "Brush the coat every week, and more often if the hair is long.",
        "Most cats clean themselves and rarely need a bath."],
    ("cat", "activity"): [
        "Play for about ten minutes, two times a day.",
        "Offer a scratching post, so the sofa stays safe.",
        "A high place near a window is a favourite spot for many cats."],
    ("cat", "safety"): [
        "Put a net on open windows and balconies.",
        "Keep lilies out of the house. These plants are very poisonous for cats.",
        "Look inside the washing machine before you start it."],
    ("bird", "food"): [
        "Mix bird food with small pieces of fresh vegetables.",
        "Change the water every day.",
        "Never give avocado, chocolate or salty snacks."],
    ("bird", "cleaning"): [
        "Remove old food and droppings from the cage every day.",
        "Wash the whole cage once a week and let it dry.",
        "Many birds enjoy a shallow bowl of water for bathing."],
    ("bird", "activity"): [
        "Let the bird fly in a closed room every day, while you watch.",
        "Change the toys from time to time.",
        "Talk to your bird. Many birds feel lonely without company."],
    ("bird", "safety"): [
        "Switch off the ceiling fan before you open the cage.",
        "Keep the cage away from the kitchen. Smoke and pan fumes are dangerous for birds.",
        "Do not put the cage in strong sun."],
    ("rabbit", "food"): [
        "Fresh hay must be ready all day. It is the main food of a rabbit.",
        "Add some leafy greens every day, and only a little sweet fruit.",
        "A rabbit that stops eating needs a vet on the same day."],
    ("rabbit", "cleaning"): [
        "Clean the toilet corner every day.",
        "Brush the coat every week.",
        "Do not bathe a rabbit in water. It causes a lot of stress."],
    ("rabbit", "activity"): [
        "A rabbit needs some hours outside the cage every day.",
        "Give it a box or tunnel to hide in.",
        "Rabbits like company. Spend time with your rabbit every day."],
    ("rabbit", "safety"): [
        "Cover electric wires. Rabbits like to bite them.",
        "Keep the rabbit cool in summer, with shade and fresh water.",
        "Lift a rabbit with both hands and support its back legs."],
    ("fish", "food"): [
        "Give only as much food as the fish can eat in about two minutes.",
        "Too much food makes the water dirty.",
        "Use food for your type of fish."],
    ("fish", "cleaning"): [
        "Change a part of the water every week, not all of it.",
        "Treat tap water with a water conditioner before you add it.",
        "Rinse the filter in old tank water, not under the tap."],
    ("fish", "activity"): [
        "A bigger tank is easier to keep healthy than a small bowl.",
        "Add plants or stones, so the fish can hide.",
        "Ask in the shop which fish can live together."],
    ("fish", "safety"): [
        "Keep the tank away from strong sun.",
        "Never use soap in the tank.",
        "Do not tap on the glass. It frightens the fish."],
}
''')
    kit.gemini(o, "Writes care tips with Gemini, with a demo mode that needs no key.", '''
def care_tips(pet, topic):
    """Returns (list of tips, source). Source is "gemini" or "demo"."""
    if settings.GEMINI_API_KEY:
        try:
            return split_tips(ask_gemini(build_prompt(pet, topic))), "gemini"
        except (requests.RequestException, ValueError) as error:
            # Log only the error type, so private data never reaches the logs.
            logger.warning("Gemini failed: %s", type(error).__name__)
    return TIPS[(pet.species, topic)], "demo"


def build_prompt(pet, topic):
    # We send only the kind, the breed and the age. No names and no notes.
    return (
        "Give 4 short, basic care tips in simple English.\\n"
        f"Pet: {pet.get_species_display()}, age: {pet.age}\\n"
        f"Breed: {pet.breed or 'not known'}\\n"
        f"Topic: {dict(TOPICS)[topic]}\\n"
        "Write one tip on each line, without numbers or Markdown. "
        "Do not name an illness, a medicine or a dose. "
        "If something can be dangerous, say that a vet must be asked."
    )


def split_tips(answer):
    """One tip for each line, without signs such as - or *."""
    return [line.strip(" -*") for line in answer.splitlines() if line.strip(" -*")]
''', "@@DEMO@@")
    f = o.root / "pets/services/ai.py"
    f.write_text(f.read_text().replace("\n\n\n@@DEMO@@", ""))
    o.replace("pets/services/ai.py", "from django.conf import settings\n", "from django.conf import settings\n\nfrom .tips import TIPS, TOPICS\n")
    o.replace(V, "from .services.schedule import complete, group_reminders\n", "from .services.ai import care_tips\nfrom .services.schedule import complete, group_reminders\nfrom .services.tips import TOPICS, VET_NOTE\n")
    o.append(V, '''

@login_required
def pet_tips(request, pk):
    pet = get_object_or_404(Pet.objects.visible_to(request.user), pk=pk)
    context = {"pet": pet, "topics": TOPICS, "vet_note": VET_NOTE}
    topic = request.POST.get("topic")
    if topic in dict(TOPICS):
        context["tips"], context["source"] = care_tips(pet, topic)
        context["topic"] = topic
    return render(request, "pets/pet_tips.html", context)
''')
    o.replace("pets/urls.py", '''    path("reminders/", views''', '''    path("pets/<int:pk>/tips/", views.pet_tips, name="pet_tips"),
    path("reminders/", views''')
    o.page("pet_tips", "Care tips", '''
<a href="{% url 'pet_detail' pet.pk %}">Back to {{ pet }}</a>
<h1 class="h3 mt-2">Care tips for {{ pet }}</h1>
<p class="text-secondary">{{ pet.get_species_display }}, {{ pet.age }} old. Choose a topic.</p>
<form method="post" class="d-flex flex-wrap gap-2 mb-3">
  {% csrf_token %}
  {% for value, label in topics %}
  <button class="btn {% if value == topic %}btn-brand{% else %}btn-outline-secondary{% endif %}"
          type="submit" name="topic" value="{{ value }}">{{ label }}</button>
  {% endfor %}
</form>
{% if tips %}
<div class="card card-body mb-3">
  <h2 class="h6">Tips ''' + kit.SOURCE.replace("@v@", "source") + '''</h2>
  <ul class="mb-0">
    {% for tip in tips %}
    <li class="mb-1">{{ tip }}</li>
    {% endfor %}
  </ul>
</div>
{% endif %}
<div class="alert alert-warning">{{ vet_note }}</div>''')
    o.replace("@T@pet_detail.html", '''    {% if pet.owner == user %}
    <a class="btn btn-outline-secondary btn-sm"''', '''    <a class="btn btn-brand btn-sm" href="{% url 'pet_tips' pet.pk %}">Care tips</a>
    {% if pet.owner == user %}
    <a class="btn btn-outline-secondary btn-sm"''')

LESSON = k.t(dict(
    title="Connect the Gemini AI",
    goal="Show basic care tips from Gemini, or our own written tips when there is no key.",
    outcomes=["Keep an API key secret in .env", "Call an AI API from Python", "Set safe limits for an AI feature"],
    analogy="Asking the AI is like asking a friend who has read many pet books. The friend can give simple tips, but the friend is not a vet.",
    concepts=[("API key", "A password for a service. Never put it in code or on GitHub."),
              ("Prompt", "The instruction we send to the AI. Clear prompts give better answers."),
              ("Fallback", "A second plan that keeps the app working when the first one fails.")],
    code=[("pets/services/ai.py", "def care_tips", 9, "Try Gemini, then our own tips", ["No key means demo mode.", "Any network or answer problem also ends in demo mode.", "The page never crashes because of the AI."]),
          ("pets/services/ai.py", "def ask_gemini", 9, "The API call", ["The key goes in a header, not in the address.", "`timeout` stops us from waiting forever.", "`store: False` asks Google not to keep the chat for later use."]),
          ("pets/services/ai.py", "def build_prompt", 13, "A safe prompt", ["The pet's name and notes are not sent.", "We forbid illnesses, medicines and doses."])],
    run=kit.SERVE, open="http://127.0.0.1:8000/pets/1/tips/",
    build=["Install `requests` and `python-dotenv`.", "Copy `.env.example` to `.env`.", "Optional: get a free key from https://aistudio.google.com/ and paste it after `GEMINI_API_KEY=`.", "Load `.env` in settings.", "Write `services/tips.py` and `services/ai.py`.", "Create the Care tips page and always show the vet note.", "Privacy: on the free plan, Google may use what you send to improve its products. Never send real personal details."],
    expected=["Without a key: our own tips with a Demo mode badge", "With a key: tips with a Written by Gemini AI badge", "The yellow note about the vet is always visible"],
    mistakes=[("Demo mode is still showing with a key", "The file must be named `.env`, not `.env.txt`. Restart the server and read the terminal."),
              ("`404` from Gemini", "The model name is old. Choose a current one and change `GEMINI_MODEL` in `.env`."),
              ("The key was uploaded to GitHub", "Delete that key in Google AI Studio immediately and make a new one.")],
    task=["Create a .env file and read it in settings.", "Write your own tips for each kind of pet.", "Write a function that asks Gemini for tips.", "Show the source and a note about the vet."],
    done=["The page works without a key", ".env is listed in .gitignore", "The user can choose only our topics, not write a medical question"],
    extra="Show the tips in Hindi or Gujarati.",
    quiz=[("Why is the key in .env?", "To keep it out of the code and GitHub."),
          ("What is a fallback?", "A second plan used when the first one fails."),
          ("Why can the user not ask about an illness?", "A wrong answer could harm the pet. Only a vet can check an animal.")]))
