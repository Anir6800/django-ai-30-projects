from common import RUN
from text import K


def code(o):
    o = K.ops(o)
    M, V, F = "recipes/models.py", "recipes/views.py", "recipes/forms.py"
    o.replace(M, '''

class Ingredient(models.Model):''', '''
ALLERGIES = [
    ("gluten", "Gluten (wheat)"), ("dairy", "Milk and dairy"), ("egg", "Egg"),
    ("peanut", "Peanut"), ("tree nuts", "Tree nuts"), ("soy", "Soy"),
    ("fish", "Fish"), ("shellfish", "Shellfish"), ("mustard", "Mustard"),
]


class Ingredient(models.Model):''')
    o.append(M, '''

class FoodProfile(models.Model):
    """One user's diet, allergies and food that is always at home."""
    owner = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="food_profile"
    )
    diet = models.CharField(max_length=10, choices=DIETS, default="nonveg")
    allergies = models.JSONField(default=list, blank=True)
    staples = models.CharField(
        max_length=300, blank=True, default="salt, water, oil",
        help_text="Food you always have. It is not counted in the match score.",
    )

    def __str__(self):
        return f"Food profile of {self.owner}"
''')
    o.migration("food_profile")
    o.replace(F, "import Recipe\n", "import ALLERGIES, FoodProfile, Recipe\n")
    o.append(F, '''

class FoodProfileForm(BootstrapMixin, forms.ModelForm):
    allergies = forms.MultipleChoiceField(
        choices=ALLERGIES, required=False, widget=forms.CheckboxSelectMultiple,
        help_text="Recipes with these foods will be hidden.",
    )

    class Meta:
        model = FoodProfile
        fields = ["diet", "allergies", "staples"]
''')
    o.replace(V, "import RecipeForm, SignUpForm\nfrom .models import Recipe\n", "import FoodProfileForm, RecipeForm, SignUpForm\nfrom .models import FoodProfile, Recipe\n")
    o.append(V, '''

@login_required
def kitchen(request):
    profile, created = FoodProfile.objects.get_or_create(owner=request.user)
    form = FoodProfileForm(request.POST or None, instance=profile)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Your kitchen settings are saved.")
        return redirect("kitchen")
    return render(request, "recipes/kitchen.html", {"form": form, "profile": profile})
''')
    o.urls("recipe_delete", 'path("kitchen/", views.kitchen, name="kitchen")')
    o.write("@T@kitchen.html", '''
{% extends "recipes/base.html" %}

{% block title %}My kitchen | Recipe Finder{% endblock %}

{% block content %}
<div class="row g-4">
  <div class="col-lg-7">
    <h1 class="h3">My kitchen</h1>
    <form method="post" class="card card-body">
      {% csrf_token %}
      {% include "recipes/_fields.html" %}
      <button class="btn btn-brand" type="submit">Save</button>
    </form>
  </div>
  <div class="col-lg-5">
    <div class="alert alert-warning mt-lg-5">
      <h2 class="h6">Food safety</h2>
      <p class="mb-0">This app can miss an allergen. Always read the label on the packet.
        With a serious allergy, follow your doctor's advice, not this app.</p>
    </div>
  </div>
</div>
{% endblock %}
''')
    o.nav("About", "kitchen", "My kitchen", only_users=True)
    o.replace("recipes/admin.py", "import Ingredient, Recipe", "import FoodProfile, Ingredient, Recipe")
    o.append("recipes/admin.py", '''

@admin.register(FoodProfile)
class FoodProfileAdmin(admin.ModelAdmin):
    list_display = ["owner", "diet"]
''')


LESSON = K.lesson(
    title="Diet and allergy settings",
    goal="Let each user save a diet, allergies and food that is always at home.",
    outcomes=["Make a one-to-one table for each user", "Show many choices as checkboxes", "Save a list in a JSONField"],
    analogy="A good family cook remembers that Dadi eats no onion and Rohan cannot eat peanuts. You tell the cook once, not at every meal. This page is the cook's memory.",
    concepts=[("OneToOneField", "One user has exactly one food profile."),
              ("JSONField", "One column that can keep a Python list, such as the allergies."),
              ("get_or_create", "Opens the profile, or makes an empty one on the first visit.")],
    code=[("recipes/models.py", "class FoodProfile", 8, "One profile per user", ["`OneToOneField` stops a second profile for the same user.", "`default=list` starts with no allergies."]),
          ("recipes/forms.py", "class FoodProfileForm", 9, "Checkboxes", ["`MultipleChoiceField` accepts many answers.", "`required=False`, because many people have no allergy."]),
          ("recipes/views.py", "def kitchen", 8, "One view for show and save", ["The profile always belongs to `request.user`.", "There is no number in the address, so nobody can try another user's page."])],
    run=RUN, open="http://127.0.0.1:8000/kitchen/",
    build=["Add the `ALLERGIES` list and the `FoodProfile` model, then migrate.", "Write `FoodProfileForm` with checkboxes.", "Write the `kitchen` view and URL.", "Create `kitchen.html` with a food safety note.", "Add My kitchen to the menu for logged-in users."],
    expected=["The page shows a diet list, nine allergy checkboxes and staples", "After Save, your choices are still ticked", "Every user has separate settings"],
    mistakes=[("`UNIQUE constraint failed`", "Use `get_or_create`, not `create`, for the profile."),
              ("The form is refused when no box is ticked", "Set `required=False` for allergies."),
              ("The checkboxes look very wide", "Do not add `form-control` to checkboxes. See `BootstrapMixin`.")],
    task=["Create a FoodProfile model linked one-to-one with the user.", "Show diet as a list and allergies as checkboxes.", "Save staples such as salt, water and oil.", "Write a clear food safety note on the page."],
    done=["Ticked allergies are still there after a refresh", "Another user sees their own empty settings"],
    extra="Add a Jain food choice that hides onion, garlic and potato.",
    quiz=[("When do we use OneToOneField?", "When one row belongs to exactly one other row, such as one profile per user."),
          ("Why is allergies a JSONField?", "It must keep a list with zero, one or many items."),
          ("Can this app promise that a recipe is safe?", "No. Users must still read food labels.")])
