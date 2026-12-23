# Part 15: Claims and private messages

**Project:** Smart Lost-and-Found Matcher | **Day 15 of 20** | Slides: `lesson-15.pptx` | Task: `TASK.txt`

## Goal

Let a user claim an item, talk with the other person and see the contact only after the claim is accepted.

After this part you can:

- Link two users through one row
- Show a page only to the two people involved
- Change a status safely

## The idea in simple words

At a real lost-and-found desk you must first describe your item. Only when the clerk agrees do you get it. Accepting a claim is that moment.

- **Claim:** A saved request that joins one item with one user, plus a status.
- **Status:** A field that shows the current step: waiting, accepted or rejected.
- **UniqueConstraint:** A database rule. Here, one user can claim an item only once.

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

Open http://127.0.0.1:8000/claims/ in your browser.

## Build it yourself, step by step

1. Add `Claim`, `Message` and the `returned` field, then migrate.
2. Write `services/claims.py`, which saves the match score too.
3. Add the claim form, list and detail pages.
4. Add Accept and Reject for the owner.
5. Update `contact_visible_to`.
6. Add the Mark as returned button.

## Files in this part

| File | Status |
|---|---|
| `lostfound/admin.py` | changed |
| `lostfound/forms.py` | changed |
| `lostfound/migrations/0004_claims.py` | new |
| `lostfound/models.py` | changed |
| `lostfound/services/claims.py` | new |
| `lostfound/templates/lostfound/_status.html` | new |
| `lostfound/templates/lostfound/base.html` | changed |
| `lostfound/templates/lostfound/claim_detail.html` | new |
| `lostfound/templates/lostfound/claim_list.html` | new |
| `lostfound/templates/lostfound/item_detail.html` | changed |
| `lostfound/urls.py` | changed |
| `lostfound/views.py` | changed |

## Code explained

### Who may see a claim

`lostfound/models.py`

```python
class ClaimQuerySet(models.QuerySet):
    def for_user(self, user):
        """Claims the user sent, and claims on the user's items."""
        return self.filter(Q(claimant=user) | Q(item__owner=user))
```

- The person who sent it, or the owner of the item.
- Every claim page starts from this filter.

### When the contact is shown

`lostfound/models.py`

```python
def contact_visible_to(self, user):
    """The owner, and people whose claim was accepted."""
    if self.owner_id is None or not user.is_authenticated:
        return False
    accepted = self.claims.filter(claimant=user, status="accepted")
    return self.owner == user or accepted.exists()
```

- The owner always sees it.
- Another user needs an accepted claim.
- This one function protects every page.

### Accept or reject

`lostfound/views.py`

```python
def claim_answer(request, pk):
    claim = get_object_or_404(Claim, pk=pk, item__owner=request.user, status="pending")
    claim.status = "accepted" if request.POST.get("answer") == "accept" else "rejected"
    claim.save(update_fields=["status"])
    messages.success(request, f"The claim is {claim.status}.")
    return redirect("claim_detail", pk=claim.pk)
```

- The search allows only the item's owner and only a waiting claim.
- So nobody can accept their own claim.

## Expected output

- The other user sees `Hidden until the claim is accepted`
- After Accept, the contact is visible to that user only
- Both people can send messages on the claim page

![Part 15 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `UNIQUE constraint failed` when claiming twice | Look for an old claim first and open it. |
| A third user can open the claim | Start with `Claim.objects.for_user(request.user)`. |
| Accept does nothing | The button must be inside a POST form and needs a `name` and `value`. |

## Quick quiz

1. Who can accept a claim?

   <details><summary>Answer</summary>Only the owner of the item, and only while it is waiting.</details>

2. Why do we use a UniqueConstraint?

   <details><summary>Answer</summary>The database itself stops a second claim from the same user.</details>

3. Why should a claimant write a hidden detail?

   <details><summary>Answer</summary>Anyone can copy what is in the photo, but only the real owner knows the rest.</details>

---

Next: [Part 16](../part-16/README.md)
