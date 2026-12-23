from common import lesson, nav
from text import P

T = "market/templates/market/"

def code(o):
    M, V = "market/models.py", "market/views.py"
    o.replace(M, "from django.core.validators", "from django.conf import settings\nfrom django.core.validators")
    o.replace(M, '''class Product(models.Model):
''', '''class Product(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        null=True, blank=True, related_name="products",
        help_text="Empty means a sample product",
    )
''')
    o.run("manage.py", "makemigrations", "market", "-n", "product_owner")
    o.replace(V, '''    products = Product.objects.select_related("category")
''', '''    products = Product.objects.select_related("category", "owner")
''')
    for v in ("update", "delete"):
        o.replace(V, f'''def product_{v}(request, pk):
    product = get_object_or_404(Product, pk=pk)''', f'''def product_{v}(request, pk):
    product = get_object_or_404(Product, pk=pk, owner=request.user)''')
    o.replace(V, '''        product = form.save()
''', '''        product = form.save(commit=False)
        product.owner = request.user
        product.save()
''')
    o.append(V, '''

@login_required
def my_products(request):
    products = request.user.products.select_related("category", "owner")
    context = {"products": products, "heading": "My products"}
    return render(request, "market/product_list.html", context)
''')
    o.replace("market/urls.py", '''    path("products/<int:pk>/",''', '''    path("products/mine/", views.my_products, name="my_products"),
    path("products/<int:pk>/",''')
    o.write(T + "_seller.html", '''
{% if product.owner is None %}<span class="badge text-bg-secondary">Sample</span>
{% elif product.owner == user %}<span class="badge text-bg-success">My product</span>
{% else %}<span class="small text-secondary">Seller: {{ product.owner.username }}</span>{% endif %}
''')
    L, D = T + "product_list.html", T + "product_detail.html"
    o.replace(L, "mb-0\">Products</h1>", "mb-0\">{{ heading|default:\"Products\" }}</h1>")
    o.replace(L, '''        <h2 class="h5 mt-2 mb-1">''', '''        {% include "market/_seller.html" %}
        <h2 class="h5 mt-2 mb-1">''')
    o.replace(D, '''    <h1 class="h3 mt-2">''', '''    {% include "market/_seller.html" %}
    <h1 class="h3 mt-2">''')
    o.replace(D, "{% if user.is_authenticated %}", "{% if product.owner == user %}")
    nav(o, P, "My products", "my_products")
    o.replace("market/admin.py", '"condition", "price", "created_at"', '"owner", "condition", "price", "created_at"')

LESSON = lesson(
    title="Sellers and permissions",
    goal="Connect every product to its seller, so everyone can see it but only the seller can change it.",
    outcomes=["Add an owner to a model", "Show a user only their own rows", "Stop users from editing other people's data"],
    analogy="In a street market everyone can look at every stall. But only the person behind the stall can change the price tag.",
    concepts=[("Owner", "The user who created the row. We save it with a ForeignKey."),
              ("Authorization", "Checking what you are allowed to do, after we know who you are."),
              ("Public and private", "The product is public. The Edit and Delete pages and the contact are not.")],
    code=[("market/models.py", "    owner = ", 5, "The seller of a product", ["`CASCADE` removes the products when the user account is deleted.", "Sample products have no owner, so `null=True`."]),
          ("market/views.py", "def product_create", 9, "Save the owner", ["`commit=False` makes the object but does not save it yet.", "We set the owner from the login, never from the form."]),
          ("market/views.py", "def product_update", 3, "Block other users", ["The search includes `owner=request.user`.", "Other users get a 404 for the edit page."])],
    open="http://127.0.0.1:8000/products/mine/",
    build=["Add the `owner` field to `Product`, then migrate.", "Set the owner in `product_create`.", "Use `owner=request.user` in edit and delete.", "Write the `my_products` view.", "Show the seller with `_seller.html`.", "Add My products to the menu."],
    expected=["Your own product has a My product badge and Edit/Delete buttons", "Other users see your username but no Edit button", "The page `/products/mine/` shows only your products"],
    mistakes=[("`NOT NULL constraint failed`", "Use `null=True` because sample products have no owner."),
              ("Only the buttons are hidden", "Hiding is not security. Check the owner in the view too."),
              ("`no such column: owner_id`", "Run `makemigrations` and `migrate`.")],
    task=["Add an owner to each product.", "Allow only the owner to edit or delete.", "Create a My products page.", "Show the seller on the product page.", "Test with two different accounts."],
    done=["User B gets a 404 for the edit page of user A", "My products shows only your own products"],
    extra="Create a public page that shows all products of one seller.",
    quiz=[("Authentication or authorization: which one checks permission?", "Authorization."),
          ("Why use commit=False?", "To add the owner before saving."),
          ("Is hiding the Edit button enough?", "No. The view must also check the owner.")])
