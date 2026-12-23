from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from .forms import IngredientFormSet, RecipeForm, SignUpForm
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


def signup(request):
    form = SignUpForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, f"Welcome, {user.username}!")
        return redirect("recipe_list")
    context = {"form": form, "heading": "Create your account", "button": "Sign up"}
    return render(request, "notebook/form.html", context)


def recipe_list(request):
    recipes = Recipe.objects.visible_to(request.user)
    return render(request, "notebook/recipe_list.html", {"recipes": recipes})


def recipe_detail(request, pk):
    recipe = get_object_or_404(Recipe.objects.visible_to(request.user), pk=pk)
    return render(request, "notebook/recipe_detail.html", {"recipe": recipe})


@login_required
def recipe_create(request):
    form = RecipeForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        recipe = form.save(commit=False)
        recipe.owner = request.user
        recipe.save()
        messages.success(request, "Recipe added. Now add the ingredients.")
        return redirect("recipe_ingredients", pk=recipe.pk)
    context = {"form": form, "heading": "Add a recipe"}
    return render(request, "notebook/form.html", context)


@login_required
def recipe_update(request, pk):
    recipe = get_object_or_404(Recipe, pk=pk, owner=request.user)
    form = RecipeForm(request.POST or None, instance=recipe)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Recipe updated.")
        return redirect("recipe_detail", pk=recipe.pk)
    return render(request, "notebook/form.html", {"form": form, "heading": "Edit recipe"})


@login_required
def recipe_delete(request, pk):
    recipe = get_object_or_404(Recipe, pk=pk, owner=request.user)
    if request.method == "POST":
        recipe.delete()
        messages.success(request, "Recipe deleted.")
        return redirect("recipe_list")
    return render(request, "notebook/confirm_delete.html", {"object": recipe})


@login_required
def recipe_ingredients(request, pk):
    recipe = get_object_or_404(Recipe, pk=pk, owner=request.user)
    formset = IngredientFormSet(request.POST or None, instance=recipe)
    if request.method == "POST" and formset.is_valid():
        formset.save()
        messages.success(request, "Ingredients saved.")
        return redirect("recipe_detail", pk=recipe.pk)
    context = {"recipe": recipe, "formset": formset}
    return render(request, "notebook/recipe_ingredients.html", context)
