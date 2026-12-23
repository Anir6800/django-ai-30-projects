from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from .forms import ItemForm, OutfitForm, SignUpForm, WeatherForm
from .models import ClothingItem, Plan
from .services.make_plan import make_plan
from .services.weather import describe, get_weather


def home(request):
    steps = [
        {"title": "Add your clothes", "text": "Type, colour and warmth."},
        {"title": "Choose city and occasion", "text": "Office, college, party or more."},
        {"title": "Get outfits", "text": "See a score and the reasons."},
    ]
    return render(request, "outfits/home.html", {"steps": steps})


def about(request):
    return render(request, "outfits/about.html")


def signup(request):
    form = SignUpForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, f"Welcome, {user.username}!")
        return redirect("item_list")
    context = {"form": form, "heading": "Create your account", "button": "Sign up"}
    return render(request, "outfits/form.html", context)


def item_list(request):
    items = ClothingItem.objects.visible_to(request.user)
    return render(request, "outfits/item_list.html", {"items": items})


def item_detail(request, pk):
    item = get_object_or_404(ClothingItem.objects.visible_to(request.user), pk=pk)
    return render(request, "outfits/item_detail.html", {"item": item})


@login_required
def item_create(request):
    form = ItemForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        item = form.save(commit=False)
        item.owner = request.user
        item.save()
        messages.success(request, "Item added.")
        return redirect("item_detail", pk=item.pk)
    context = {"form": form, "heading": "Add an item"}
    return render(request, "outfits/form.html", context)


@login_required
def item_update(request, pk):
    item = get_object_or_404(ClothingItem, pk=pk, owner=request.user)
    form = ItemForm(request.POST or None, instance=item)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Item updated.")
        return redirect("item_detail", pk=item.pk)
    return render(request, "outfits/form.html", {"form": form, "heading": "Edit item"})


@login_required
def item_delete(request, pk):
    item = get_object_or_404(ClothingItem, pk=pk, owner=request.user)
    if request.method == "POST":
        item.delete()
        messages.success(request, "Item deleted.")
        return redirect("item_list")
    return render(request, "outfits/confirm_delete.html", {"object": item})


def weather(request):
    form = WeatherForm(request.GET or None)
    context = {"form": form}
    if form.is_valid():
        now = get_weather(**form.cleaned_data)
        context.update(weather=now, advice=describe(now))
    return render(request, "outfits/weather.html", context)


@login_required
def wear(request):
    form = OutfitForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        plan = make_plan(request.user, **form.cleaned_data)
        return redirect("plan_detail", pk=plan.pk)
    return render(request, "outfits/wear.html", {"form": form})


@login_required
def plan_list(request):
    plans = request.user.plans.select_related("city")
    return render(request, "outfits/plan_list.html", {"plans": plans})


@login_required
def plan_detail(request, pk):
    plan = get_object_or_404(Plan, pk=pk, owner=request.user)
    context = {"plan": plan, "weather": plan.weather, "outfits": plan.outfits,
               "tip": plan.tip, "tip_source": plan.tip_source}
    return render(request, "outfits/plan_detail.html", context)


@login_required
def plan_delete(request, pk):
    plan = get_object_or_404(Plan, pk=pk, owner=request.user)
    if request.method == "POST":
        plan.delete()
        messages.success(request, "Plan deleted.")
        return redirect("plan_list")
    return render(request, "outfits/confirm_delete.html", {"object": plan})
