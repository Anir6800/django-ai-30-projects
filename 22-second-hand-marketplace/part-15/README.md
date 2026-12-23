# Part 15: Offers, counter-offers and practice payment

**Project:** Second-Hand Product Marketplace | **Day 15 of 20** | Slides: `lesson-15.pptx` | Task: `TASK.txt`

## Goal

Let buyer and seller agree on a price with offers, and finish with a clearly marked practice payment.

After this part you can:

- Follow a process with statuses
- Check whose turn it is
- Save several changes together with a transaction

## The idea in simple words

It is like bargaining in a market. You say 500, the seller says 650, you say 600. Each person speaks in turn, and it ends when one says yes.

- **Status:** A field that shows the current step: open, accepted, paid or closed.
- **Turn:** Only the person who must answer now can accept or send a new price.
- **Transaction:** All changes are saved together, or none of them.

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

Open http://127.0.0.1:8000/offers/ in your browser.

## Build it yourself, step by step

1. Add the product status, `Offer` and `OfferStep`, then migrate.
2. Write all rules in `services/offers.py`.
3. Write the five offer views and URLs.
4. Create the list, detail and payment templates.
5. Show the contact only after an accepted offer.
6. Test with two browsers or one private window.

## Files in this part

| File | Status |
|---|---|
| `market/admin.py` | changed |
| `market/forms.py` | changed |
| `market/migrations/0004_offers.py` | new |
| `market/models.py` | changed |
| `market/services/offers.py` | new |
| `market/templates/market/_status.html` | new |
| `market/templates/market/base.html` | changed |
| `market/templates/market/offer_detail.html` | new |
| `market/templates/market/offer_list.html` | new |
| `market/templates/market/offer_pay.html` | new |
| `market/templates/market/product_detail.html` | changed |
| `market/templates/market/product_list.html` | changed |
| `market/urls.py` | changed |
| `market/views.py` | changed |

## Code explained

### Send a new price back

`market/services/offers.py`

```python
def counter(offer, user, amount):
    """Sends a new price back. Then the other person must answer."""
    check_turn(offer, user)
    check_amount(offer.product, amount)
    offer.amount = amount
    offer.waiting_for_seller = not offer.waiting_for_seller
    offer.save()
    offer.steps.create(sender=user, text=f"Asked for Rs {amount}")
```

- First we check the turn and the amount.
- `not` changes the turn to the other person.
- Every step is saved in the history.

### Accept the price

`market/services/offers.py`

```python
def accept(offer, user):
    check_turn(offer, user)
    if offer.product.status != "available":
        raise OfferError("This product is already reserved or sold.")
    set_status(offer, "accepted", "reserved")
    offer.steps.create(sender=user, text=f"Accepted Rs {offer.amount}")
```

- The product must still be available.
- Now it is reserved, so nobody else can buy it.

### A practice payment

`market/services/offers.py`

```python
def pretend_pay(offer, user):
    """Practice only. No money moves and we never ask for card or UPI details."""
    if offer.buyer != user or offer.status != "accepted":
        raise OfferError("Only the buyer of an accepted offer can do this.")
    set_status(offer, "paid", "sold")
    offer.steps.create(sender=user, text=f"Practice payment of Rs {offer.amount}")
    offer.product.offers.filter(status="open").update(status="closed")
```

- We never ask for card, UPI or OTP details.
- A real shop must use a payment company and its test mode first.

## Expected output

- Buyer and seller see the same history of prices
- The contact is hidden until the offer is accepted
- After the practice payment the product is marked Sold

![Part 15 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `It is not your turn to answer.` | Log in as the other user. This rule is correct. |
| A third user can open the offer | Start with `Offer.objects.for_user(request.user)`. |
| There is no Make an offer button | Sample products and your own products do not have it. |

## Quick quiz

1. Who can accept an offer?

   <details><summary>Answer</summary>Only the person whose turn it is: the seller or the buyer.</details>

2. What does transaction.atomic do?

   <details><summary>Answer</summary>It saves all changes together, or none of them if there is an error.</details>

3. Why do we not build a card form?

   <details><summary>Answer</summary>Card data is very sensitive. Only a payment company should handle it.</details>

---

Next: [Part 16](../part-16/README.md)
