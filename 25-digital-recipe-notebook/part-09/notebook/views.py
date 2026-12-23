from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render

from .forms import RecipeForm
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


def recipe_create(request):
    form = RecipeForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        recipe = form.save()
        messages.success(request, "Recipe added.")
        return redirect("recipe_detail", pk=recipe.pk)
    context = {"form": form, "heading": "Add a recipe"}
    return render(request, "notebook/form.html", context)


def recipe_update(request, pk):
    recipe = get_object_or_404(Recipe, pk=pk)
    form = RecipeForm(request.POST or None, instance=recipe)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Recipe updated.")
        return redirect("recipe_detail", pk=recipe.pk)
    return render(request, "notebook/form.html", {"form": form, "heading": "Edit recipe"})


def recipe_delete(request, pk):
    recipe = get_object_or_404(Recipe, pk=pk)
    if request.method == "POST":
        recipe.delete()
        messages.success(request, "Recipe deleted.")
        return redirect("recipe_list")
    return render(request, "notebook/confirm_delete.html", {"object": recipe})
