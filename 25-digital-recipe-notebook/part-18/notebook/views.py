from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import IngredientFormSet, PlanForm, RecipeForm, SignUpForm
from .models import MEALS, PlannedMeal, Recipe, ShoppingList
from .services.ideas import get_idea
from .services.plan import week_plan, week_start
from .services.shopping import save_list, save_ticks
from .services.stats import dashboard_stats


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
    query = request.GET.get("q", "").strip()
    meal = request.GET.get("meal", "")
    if query:
        # distinct() is needed, because one recipe can match with several ingredients.
        recipes = recipes.filter(
            Q(title__icontains=query) | Q(ingredients__name__icontains=query)
        ).distinct()
    if meal in dict(MEALS):
        recipes = recipes.filter(meal=meal)
    page = Paginator(recipes, 6).get_page(request.GET.get("page"))
    context = {"page": page, "query": query, "meal": meal, "meals": MEALS}
    return render(request, "notebook/recipe_list.html", context)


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


@login_required
def plan(request):
    start = week_start(request.GET.get("week", ""))
    form = PlanForm(request.POST or None, user=request.user, initial={"date": first_day(start)})
    if request.method == "POST" and form.is_valid():
        meal = form.save(commit=False)
        meal.owner = request.user
        meal.save()
        messages.success(request, f"Added {meal}.")
        return redirect_to_week(meal.date)
    context = {"form": form, "plan": week_plan(request.user, start)}
    return render(request, "notebook/plan.html", context)


def first_day(start):
    """Today if it is in this week, otherwise Monday."""
    today = timezone.localdate()
    return today if week_start(today.isoformat()) == start else start


def redirect_to_week(day):
    return redirect(f"{reverse('plan')}?week={day.isoformat()}")


@login_required
@require_POST
def plan_delete(request, pk):
    meal = get_object_or_404(PlannedMeal, pk=pk, owner=request.user)
    day = meal.date
    meal.delete()
    return redirect_to_week(day)


@login_required
@require_POST
def plan_idea(request):
    start = week_start(request.POST.get("week", ""))
    plan = week_plan(request.user, start)
    if not plan["items"]:
        messages.warning(request, "Plan a meal with ingredients first.")
        return redirect_to_week(start)
    planned = [meal.recipe_id for day, meals in plan["days"] for meal in meals]
    others = Recipe.objects.visible_to(request.user).exclude(pk__in=planned)
    names = [item["name"] for item in plan["items"]]
    idea, source = get_idea(names, others.prefetch_related("ingredients"))
    form = PlanForm(user=request.user, initial={"date": first_day(start)})
    context = {"form": form, "plan": plan, "idea": idea, "idea_source": source}
    return render(request, "notebook/plan.html", context)


@login_required
@require_POST
def shopping_save(request):
    start = week_start(request.POST.get("week", ""))
    plan = week_plan(request.user, start)
    if not plan["items"]:
        messages.warning(request, "Plan a meal with ingredients first.")
        return redirect_to_week(start)
    shopping_list = save_list(request.user, plan)
    return redirect("shopping_detail", pk=shopping_list.pk)


@login_required
def shopping_list(request):
    lists = request.user.shopping_lists.prefetch_related("items")
    status = request.GET.get("status", "")
    if status in ("open", "finished"):
        lists = lists.filter(finished=status == "finished")
    page = Paginator(lists, 10).get_page(request.GET.get("page"))
    return render(request, "notebook/shopping_list.html", {"page": page, "status": status})


@login_required
def shopping_detail(request, pk):
    shopping = get_object_or_404(ShoppingList, pk=pk, owner=request.user)
    if request.method == "POST":
        save_ticks(shopping, request.POST.getlist("done"))
        messages.success(request, "Ticks saved.")
        return redirect("shopping_detail", pk=pk)
    return render(request, "notebook/shopping_detail.html", {"shopping": shopping})


@login_required
def shopping_delete(request, pk):
    shopping = get_object_or_404(ShoppingList, pk=pk, owner=request.user)
    if request.method == "POST":
        shopping.delete()
        messages.success(request, "Shopping list deleted.")
        return redirect("shopping_list")
    return render(request, "notebook/confirm_delete.html", {"object": shopping})


@login_required
def dashboard(request):
    return render(request, "notebook/dashboard.html", {"stats": dashboard_stats(request.user)})
