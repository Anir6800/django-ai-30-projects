from django.shortcuts import get_object_or_404, render

from .models import Recipe


def home(request):
    steps = [
        {"title": "Write your recipes", "text": "Add ingredients with amounts."},
        {"title": "Plan the week", "text": "Choose a dish and the number of people."},
        {"title": "Go shopping", "text": "Tick each item when you buy it."},
    ]
    return render(request, "notebook/home.html", {"steps": steps})


def about(request):
    return render(request, "notebook/about.html")


def recipe_list(request):
    recipes = Recipe.objects.all()
    return render(request, "notebook/recipe_list.html", {"recipes": recipes})


def recipe_detail(request, pk):
    recipe = get_object_or_404(Recipe, pk=pk)
    return render(request, "notebook/recipe_detail.html", {"recipe": recipe})
