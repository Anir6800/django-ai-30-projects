# Part 11: Privacy: who can see what

**Project:** Blood Donor Finder | **Day 11 of 20** | Slides: `lesson-11.pptx` | Task: `TASK.txt`

## Goal

Connect a donor profile to its owner, and show other people only what the donor agreed to.

After this part you can:

- Use a OneToOneField
- Filter data by permission
- Stop users from editing other people's data

## The idea in simple words

A donor is like a person who puts a card on the hospital notice board. The card says O+ and Maninagar. The phone number stays with the clerk.

- **OneToOneField:** A link where one account has only one donor profile.
- **Authorization:** Checking what you are allowed to do, after we know who you are.
- **Custom QuerySet:** Your own reusable filter, such as `visible_to(user)`.

## Run this part

This folder is a complete project. Open a terminal **inside this folder** and run:

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

Or on Mac/Linux:

```bash
source venv/bin/activate
```

Then:

```bash
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

Open http://127.0.0.1:8000/donors/ in your browser.

## Build it yourself, step by step

1. Add the `owner` field to `Donor`.
2. Add `DonorQuerySet` with `visible_to`.
3. Run `makemigrations` and `migrate`.
4. Set the owner in `donor_create`.
5. Use `owner=request.user` in edit and delete.
6. Add `@login_required` to the list and detail pages.

## Files in this part

| File | Status |
|---|---|
| `donors/admin.py` | changed |
| `donors/migrations/0002_donor_owner.py` | new |
| `donors/models.py` | changed |
| `donors/templates/donors/donor_detail.html` | changed |
| `donors/templates/donors/donor_list.html` | changed |
| `donors/views.py` | changed |

## Code explained

### One rule, used everywhere

`donors/models.py`

```python
class DonorQuerySet(models.QuerySet):
    def visible_to(self, user):
        """Available donors who agreed to be listed, plus the user's own profile."""
        return self.filter(Q(consent=True, available=True) | Q(owner=user))
```

- Only donors with permission are listed.
- `|` means OR, so you always see your own profile.

### One profile for each user

`donors/views.py`

```python
def donor_create(request):
    mine = Donor.objects.filter(owner=request.user).first()
    if mine:  # one account has only one donor profile
        return redirect("donor_update", pk=mine.pk)
    form = DonorForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        donor = form.save(commit=False)
        donor.owner = request.user
        donor.save()
        messages.success(request, "Donor added.")
        return redirect("donor_detail", pk=donor.pk)
    context = {"form": form, "heading": "Become a donor"}
    return render(request, "donors/form.html", context)
```

- If a profile exists, we open the edit page.
- `commit=False` lets us set the owner before saving.
- The owner comes from the login, never from the form.

### Block other users

`donors/views.py`

```python
def donor_update(request, pk):
    donor = get_object_or_404(Donor, pk=pk, owner=request.user)
    form = DonorForm(request.POST or None, instance=donor)
```

- The search includes `owner=request.user`.
- Other users get a 404 page.

## Expected output

- Guests must log in to see donors
- Only you can see your phone number
- A donor who turns off `I can donate now` disappears from the list

![Part 11 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `UNIQUE constraint failed: donors_donor.owner_id` | One user cannot have two profiles. Open the edit page instead. |
| Only the buttons are hidden | Hiding is not security. Check the owner in the view too. |
| `no such column: owner_id` | Run `makemigrations` and `migrate`. |

## Quick quiz

1. ForeignKey or OneToOneField: which one allows only one profile per user?

   <details><summary>Answer</summary>OneToOneField.</details>

2. Why must a guest log in to see donors?

   <details><summary>Answer</summary>Blood group is health data, so we do not show it to the whole internet.</details>

3. Is hiding the phone in the template enough?

   <details><summary>Answer</summary>It hides it on the page, but views and the API must follow the same rule.</details>

---

Next: [Part 12](../part-12/README.md)
