from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from .forms import FindForm, FoodProfileForm, RecipeForm, SignUpForm
from .models import DIETS, FoodProfile, FoodSearch, Recipe
from .services.search import run_search
from .services.stats import dashboard_stats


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
    query = request.GET.get("q", "").strip()
    diet = request.GET.get("diet", "")
    minutes = request.GET.get("minutes", "")
    if query:
        recipes = recipes.filter(Q(title__icontains=query) | Q(ingredients__icontains=query))
    if diet in dict(DIETS):
        recipes = recipes.filter(diet=diet)
    if minutes in ("15", "30"):
        recipes = recipes.filter(minutes__lte=minutes)
    page = Paginator(recipes, 6).get_page(request.GET.get("page"))
    context = {"page": page, "query": query, "diet": diet, "minutes": minutes, "diets": DIETS}
    return render(request, "recipes/recipe_list.html", context)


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
    searches = request.user.searches.all()
    level = request.GET.get("level", "")
    if level == "low":
        searches = searches.filter(best_score__lt=50)
    elif level == "high":
        searches = searches.filter(best_score__gte=50)
    page = Paginator(searches, 10).get_page(request.GET.get("page"))
    return render(request, "recipes/search_list.html", {"page": page, "level": level})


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


@login_required
def dashboard(request):
    return render(request, "recipes/dashboard.html", {"stats": dashboard_stats(request.user)})
