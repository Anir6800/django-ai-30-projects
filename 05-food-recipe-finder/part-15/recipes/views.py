from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from .forms import FindForm, FoodProfileForm, RecipeForm, SignUpForm
from .models import FoodProfile, FoodSearch, Recipe
from .services.search import run_search


def home(request):
    steps = [
        {"title": "Tell us your diet", "text": "Set your diet and allergies once."},
        {"title": "Type your ingredients", "text": "Example: rice, onion, tomato."},
        {"title": "Start cooking", "text": "See the match and what is missing."},
    ]
    return render(request, "recipes/home.html", {"steps": steps})


def about(request):
    return render(request, "recipes/about.html")


def signup(request):
    form = SignUpForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, f"Welcome, {user.username}!")
        return redirect("recipe_list")
    context = {"form": form, "heading": "Create your account", "button": "Sign up"}
    return render(request, "recipes/form.html", context)


def recipe_list(request):
    recipes = Recipe.objects.visible_to(request.user)
    return render(request, "recipes/recipe_list.html", {"recipes": recipes})


def recipe_detail(request, pk):
    recipe = get_object_or_404(Recipe.objects.visible_to(request.user), pk=pk)
    return render(request, "recipes/recipe_detail.html", {"recipe": recipe})


@login_required
def recipe_create(request):
    form = RecipeForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        recipe = form.save(commit=False)
        recipe.owner = request.user
        recipe.save()
        messages.success(request, "Recipe added.")
        return redirect("recipe_detail", pk=recipe.pk)
    return render(request, "recipes/form.html", {"form": form, "heading": "Add a recipe"})


@login_required
def recipe_update(request, pk):
    recipe = get_object_or_404(Recipe, pk=pk, owner=request.user)
    form = RecipeForm(request.POST or None, instance=recipe)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Recipe updated.")
        return redirect("recipe_detail", pk=recipe.pk)
    return render(request, "recipes/form.html", {"form": form, "heading": "Edit recipe"})


@login_required
def recipe_delete(request, pk):
    recipe = get_object_or_404(Recipe, pk=pk, owner=request.user)
    if request.method == "POST":
        recipe.delete()
        messages.success(request, "Recipe deleted.")
        return redirect("recipe_list")
    return render(request, "recipes/confirm_delete.html", {"object": recipe})


@login_required
def kitchen(request):
    profile, created = FoodProfile.objects.get_or_create(owner=request.user)
    form = FoodProfileForm(request.POST or None, instance=profile)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Your kitchen settings are saved.")
        return redirect("kitchen")
    return render(request, "recipes/kitchen.html", {"form": form, "profile": profile})


@login_required
def find(request):
    profile, created = FoodProfile.objects.get_or_create(owner=request.user)
    form = FindForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        search = run_search(request.user, **form.cleaned_data)
        return redirect("search_detail", pk=search.pk)
    return render(request, "recipes/find.html", {"form": form, "profile": profile})


@login_required
def search_list(request):
    return render(request, "recipes/search_list.html", {"searches": request.user.searches.all()})


@login_required
def search_detail(request, pk):
    search = get_object_or_404(FoodSearch, pk=pk, owner=request.user)
    return render(request, "recipes/search_detail.html", {"result": search})


@login_required
def search_delete(request, pk):
    search = get_object_or_404(FoodSearch, pk=pk, owner=request.user)
    if request.method == "POST":
        search.delete()
        messages.success(request, "Search deleted.")
        return redirect("search_list")
    return render(request, "recipes/confirm_delete.html", {"object": search})
