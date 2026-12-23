from common import MEDIA_SETTINGS, PHOTOS, SEND_PHOTO, add_sample, lesson
import samples

T = "market/templates/market/"

def code(o):
    M, V, F = "market/models.py", "market/views.py", "market/forms.py"
    o.append("requirements.txt", "Pillow>=11.0\n")
    o.append("config/settings.py", MEDIA_SETTINGS)
    o.append(M, '''

class ProductPhoto(models.Model):
    MAX_PER_PRODUCT = 4

    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="photos")
    photo = models.ImageField(upload_to="products/", help_text="JPG, PNG or WEBP, up to 4 MB")

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return f"Photo of {self.product}"
''')
    o.run("manage.py", "makemigrations", "market", "-n", "product_photo")
    o.write("market/services/__init__.py", "")
    o.write("market/services/photos.py", PHOTOS)
    o.replace(F, "from .models import Product\n", "from .models import Product, ProductPhoto\nfrom .services.photos import PhotoError, make_copy, open_photo\n")
    o.append(F, '''

class PhotoForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = ProductPhoto
        fields = ["photo"]
        widgets = {"photo": forms.FileInput(attrs={"accept": "image/*"})}

    def clean_photo(self):
        if self.instance.product.photos.count() >= ProductPhoto.MAX_PER_PRODUCT:
            raise forms.ValidationError("A product can have 4 photos. Delete one first.")
        try:
            return make_copy(open_photo(self.cleaned_data["photo"]))
        except PhotoError as error:
            raise forms.ValidationError(str(error))
''')
    o.replace(V, "from django.shortcuts", "from django.http import FileResponse, Http404\nfrom django.shortcuts")
    o.replace(V, "import ProductForm, SignUpForm\nfrom .models import Product\n", "import PhotoForm, ProductForm, SignUpForm\nfrom .models import Product, ProductPhoto\n")
    o.replace(V, '''        messages.success(request, "Product added.")
        return redirect("product_detail", pk=product.pk)
''', '''        messages.success(request, "Product added. Now add some photos.")
        return redirect("product_photos", pk=product.pk)
''')
    o.replace(V, '''        product.delete()
''', '''        for photo in product.photos.all():
            photo.photo.delete(save=False)  # remove the files from the disk too
        product.delete()
''')
    o.replace(V, '.select_related("category", "owner")\n    return', '.select_related("category", "owner").prefetch_related("photos")\n    return')
    o.replace(V, '''    products = request.user.products.select_related("category", "owner")
''', '''    products = request.user.products.select_related("category", "owner").prefetch_related("photos")
''')
    o.append(V, SEND_PHOTO + '''

def photo_file(request, pk):
    """Product photos are public, but the media folder is not."""
    return send_photo(get_object_or_404(ProductPhoto, pk=pk).photo)


@login_required
def product_photos(request, pk):
    product = get_object_or_404(Product, pk=pk, owner=request.user)
    new_photo = ProductPhoto(product=product)
    form = PhotoForm(request.POST or None, request.FILES or None, instance=new_photo)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Photo added.")
        return redirect("product_photos", pk=product.pk)
    context = {"product": product, "form": form}
    return render(request, "market/product_photos.html", context)


@login_required
def photo_delete(request, pk):
    photo = get_object_or_404(ProductPhoto, pk=pk, product__owner=request.user)
    if request.method == "POST":
        photo.photo.delete(save=False)
        photo.delete()
        messages.success(request, "Photo deleted.")
        return redirect("product_photos", pk=photo.product_id)
    return render(request, "market/confirm_delete.html", {"object": photo})
''')
    o.replace("market/urls.py", '''name="product_delete"),
''', '''name="product_delete"),
    path("products/<int:pk>/photos/", views.product_photos, name="product_photos"),
    path("photos/<int:pk>/", views.photo_file, name="photo_file"),
    path("photos/<int:pk>/delete/", views.photo_delete, name="photo_delete"),
''')
    o.write(T + "_photo.html", '''
{% with first=product.photos.all.0 %}
{% if first %}
  <img class="product-photo" src="{% url 'photo_file' first.pk %}" alt="Photo of {{ product.title }}">
{% else %}
  <div class="product-photo no-photo">No photo</div>
{% endif %}
{% endwith %}
''')
    o.write(T + "product_photos.html", '''
{% extends "market/base.html" %}

{% block title %}Photos | Campus Bazaar{% endblock %}

{% block content %}
<a href="{% url 'product_detail' product.pk %}">Back to the product</a>
<h1 class="h3 mt-3">Photos of {{ product.title }}</h1>
<div class="row g-3 mb-4">
  {% for photo in product.photos.all %}
  <div class="col-6 col-md-3">
    <div class="card overflow-hidden">
      <img class="product-photo" src="{% url 'photo_file' photo.pk %}" alt="Photo {{ forloop.counter }} of {{ product.title }}">
      <a class="btn btn-outline-danger btn-sm m-2" href="{% url 'photo_delete' photo.pk %}">Delete</a>
    </div>
  </div>
  {% empty %}
  <p>No photos yet. A product with clear photos is easier to sell.</p>
  {% endfor %}
</div>
<div class="row g-4">
  <div class="col-lg-6">
    <form method="post" enctype="multipart/form-data" class="card card-body">
      {% csrf_token %}
      {% include "market/_fields.html" %}
      <button class="btn btn-brand" type="submit">Add photo</button>
    </form>
  </div>
  <div class="col-lg-6">
    <div class="card card-body">
      <h2 class="h6">Honest photos</h2>
      <ul class="mb-0">
        <li>Use daylight and a plain background.</li>
        <li>Show scratches and other damage too.</li>
        <li>Do not show faces, documents, bills or your address.</li>
      </ul>
    </div>
  </div>
</div>
{% endblock %}
''')
    o.replace(T + "product_list.html", '''    <div class="card h-100">
''', '''    <div class="card h-100 overflow-hidden">
      {% include "market/_photo.html" %}
''')
    D = T + "product_detail.html"
    o.replace(D, '''<div class="card mt-3">
  <div class="card-body">
''', '''<div class="card mt-3 overflow-hidden">
  <div class="row g-0">
  <div class="col-md-5">
    {% include "market/_photo.html" %}
    <div class="d-flex gap-2 p-2">
      {% for photo in product.photos.all|slice:"1:" %}
      <a href="{% url 'photo_file' photo.pk %}"><img class="small-photo" src="{% url 'photo_file' photo.pk %}" alt="Photo {{ forloop.counter|add:1 }}"></a>
      {% endfor %}
    </div>
  </div>
  <div class="card-body col-md-7">
''')
    o.replace(D, '''  </div>
</div>
{% endblock %}''', '''  </div>
  </div>
</div>
{% endblock %}''')
    o.replace(D, '''    <a class="btn btn-outline-secondary btn-sm"''', '''    <a class="btn btn-outline-secondary btn-sm" href="{% url 'product_photos' product.pk %}">Photos</a>
    <a class="btn btn-outline-secondary btn-sm"''')
    o.append("market/static/market/style.css", '''
.product-photo { width: 100%; height: 190px; object-fit: cover; }
.col-md-5 > .product-photo { height: 320px; }
.small-photo { width: 72px; height: 54px; object-fit: cover; border-radius: 6px; }
.no-photo { display: grid; place-items: center; background: #e2e8f0; color: #475569; }
''')
    o.replace("market/admin.py", "import Category, Product\n", "import Category, Product, ProductPhoto\n")
    o.append("market/admin.py", '''

@admin.register(ProductPhoto)
class ProductPhotoAdmin(admin.ModelAdmin):
    list_display = ["product", "photo"]
''')
    S = "market/management/commands/seed_demo.py"
    o.replace(S, "from django.core.management", "from django.conf import settings\nfrom django.core.files.base import File\nfrom django.core.management")
    o.replace(S, "from market.models import Category, Product\n", "from market.models import Category, Product, ProductPhoto\nfrom market.services.photos import make_copy, open_photo\n")
    o.replace(S, '''

class Command(BaseCommand):''', '''
# The first product of each category gets a photo.
PHOTOS = {"Phones": "phone.jpg", "Laptops": "laptop.jpg", "Bicycles": "bicycle.jpg",
          "Books": "books.jpg", "Furniture": "chair.jpg"}


def add_photo(product, file_name):
    with open(settings.BASE_DIR / "samples" / file_name, "rb") as file:
        ProductPhoto(product=product).photo.save("photo.jpg", make_copy(open_photo(File(file))))


class Command(BaseCommand):''')
    o.replace(S, '''        self.stdout.write''', '''            first = Product.objects.get(title=rows[0][0])
            if not first.photos.exists():
                add_photo(first, PHOTOS[category_name])
        self.stdout.write''')
    for name in ("phone", "laptop", "bicycle", "books", "chair"):
        add_sample(o, f"samples/{name}.jpg", getattr(samples, name))

LESSON = lesson(
    title="Up to four photos per product",
    goal="Let the seller add up to four safe photos to each product and show them to every visitor.",
    outcomes=["Accept photo uploads safely", "Link many photos to one product", "Delete the files together with the product"],
    analogy="A buyer in a shop turns the item around and looks from all sides. Four photos let an online buyer do nearly the same.",
    concepts=[("Pillow", "A Python library that opens, changes and saves pictures."),
              ("Hidden photo data", "Phones save the time and place inside a photo. Our new copy does not have it."),
              ("prefetch_related", "Reads the photos of all products in one extra query, not one query for each.")],
    code=[("market/services/photos.py", "uploaded_file.seek(0)", 6, "Open the photo safely", ["Only JPG, PNG and WEBP are allowed.", "`convert` reads every pixel, so a damaged file is found here.", "Never trust only the file name."]),
          ("market/forms.py", "def clean_photo", 7, "Two rules in one place", ["First we count: four photos are enough.", "`make_copy` saves a new, smaller photo without the location."]),
          ("market/views.py", "def product_photos", 9, "Add a photo to your own product", ["Only the owner can open this page.", "The form gets a new photo that already knows its product."])],
    open="http://127.0.0.1:8000/products/mine/",
    build=["Run `pip install Pillow` and add it to `requirements.txt`.", "Set `MEDIA_ROOT` in settings.", "Create the `ProductPhoto` model and migrate.", "Write `services/photos.py` and `PhotoForm`.", "Write the views to add, show and delete photos.", "Show the first photo in the list.", "Test with the photos in the `samples` folder."],
    expected=["After adding a product you come to its photo page", "A fifth photo is refused", "A text file renamed to `.jpg` is refused"],
    mistakes=[("`This field is required` for the photo", "Add `enctype=\"multipart/form-data\"` to the form tag."),
              ("`Cannot use ImageField because Pillow is not installed`", "Run `pip install Pillow` in the virtual environment."),
              ("The photo is a broken picture on the page", "Check the `photo_file` URL.")],
    task=["Create a ProductPhoto model linked to Product.", "Accept only JPG, PNG and WEBP photos up to 4 MB.", "Allow at most four photos for each product.", "Show the photos on the list and detail pages.", "Delete the files when the product is deleted."],
    done=["Your product shows two photos", "Another user cannot add or delete your photos"],
    extra="Let the seller choose which photo comes first.",
    quiz=[("Where does Django put uploaded files in a request?", "request.FILES"),
          ("Why do photos have their own table?", "One product can have many photos."),
          ("Why do we remove hidden data from photos?", "It can contain the exact place of the seller's home.")])
