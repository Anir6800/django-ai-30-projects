from common import lesson

T = "captions/templates/captions/"

def code(o):
    M, V = "captions/models.py", "captions/views.py"
    o.replace(M, "from django.db import models\n", '''from django.conf import settings
from django.db import models
from django.db.models import Q
''')
    o.replace(M, '''class Post(models.Model):
''', '''class PostQuerySet(models.QuerySet):
    def visible_to(self, user):
        """Sample posts (no owner) plus the user's own posts."""
        if user.is_authenticated:
            return self.filter(Q(owner=None) | Q(owner=user))
        return self.filter(owner=None)


class Post(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        null=True, blank=True, related_name="posts",
        help_text="Empty means a sample post that everyone can see",
    )
''')
    o.replace(M, '''    created_at = models.DateTimeField(auto_now_add=True)
''', '''    created_at = models.DateTimeField(auto_now_add=True)

    objects = PostQuerySet.as_manager()
''')
    o.run("manage.py", "makemigrations", "captions", "-n", "post_owner")
    o.replace(V, 'Post.objects.select_related("topic")', 'Post.objects.visible_to(request.user).select_related("topic")')
    o.replace(V, '''def post_detail(request, pk):
    post = get_object_or_404(Post, pk=pk)''', '''def post_detail(request, pk):
    post = get_object_or_404(Post.objects.visible_to(request.user), pk=pk)''')
    for v in ("update", "delete"):
        o.replace(V, f'''def post_{v}(request, pk):
    post = get_object_or_404(Post, pk=pk)''', f'''def post_{v}(request, pk):
    post = get_object_or_404(Post, pk=pk, owner=request.user)''')
    o.replace(V, '''        post = form.save()
''', '''        post = form.save(commit=False)
        post.owner = request.user
        post.save()
''')
    o.replace(T + "post_detail.html", "{% if user.is_authenticated %}", "{% if post.owner == user %}")
    o.replace(T + "post_list.html", '''        <h2 class="h5 mt-2 mb-1">''', '''        <span class="badge {% if post.owner_id %}text-bg-success{% else %}text-bg-secondary{% endif %}">
          {% if post.owner_id %}My post{% else %}Sample{% endif %}
        </span>
        <h2 class="h5 mt-2 mb-1">''')
    o.replace("captions/admin.py", '"mood", "created_at"', '"mood", "owner", "created_at"')
    o.replace("captions/management/commands/seed_demo.py", "title=title, defaults", "title=title, owner=None, defaults")

LESSON = lesson(
    title="Private posts for each user",
    goal="Connect every post to its owner, so users can see and change only their own posts.",
    outcomes=["Add a ForeignKey to the user", "Filter data by the logged-in user", "Stop users from editing other people's data"],
    analogy="Think of lockers in a college. Everyone uses the same room, but your key opens only your own locker.",
    concepts=[("Owner", "The user who created the row. We save it with a ForeignKey."),
              ("Authorization", "Checking what you are allowed to do, after we know who you are."),
              ("Custom QuerySet", "Your own reusable filter, such as `visible_to(user)`.")],
    code=[("captions/models.py", "class PostQuerySet", 6, "One rule, used everywhere", ["`Q(...) | Q(...)` means OR.", "Guests see only sample posts.", "Every page uses this same rule."]),
          ("captions/views.py", "def post_create", 9, "Save the owner", ["`commit=False` makes the object but does not save it yet.", "We set the owner from the login, never from the form."]),
          ("captions/views.py", "def post_update", 3, "Block other users", ["The search includes `owner=request.user`.", "Other users get a 404, so they do not even learn that the post exists."])],
    open="http://127.0.0.1:8000/posts/",
    build=["Add the `owner` field to `Post`.", "Add `PostQuerySet` with `visible_to`.", "Run `makemigrations` and `migrate`.", "Set the owner in `post_create`.", "Use `owner=request.user` in edit and delete.", "Show a My post or Sample badge."],
    expected=["Sample posts have a grey badge", "Your own post has a green badge and Edit/Delete buttons", "Another user cannot open your post"],
    mistakes=[("`NOT NULL constraint failed`", "Use `null=True` because sample posts have no owner."),
              ("Only the buttons are hidden", "Hiding is not security. Check the owner in the view too."),
              ("`no such column: owner_id`", "Run `makemigrations` and `migrate`.")],
    task=["Add an owner to each post.", "Show users only sample posts and their own posts.", "Allow only the owner to edit or delete.", "Test with two different accounts."],
    done=["User B gets a 404 when opening user A's post", "Sample posts cannot be edited by normal users"],
    extra="Add a My posts page that shows only the user's own posts.",
    quiz=[("Authentication or authorization: which one checks permission?", "Authorization."),
          ("Why use commit=False?", "To add the owner before saving."),
          ("Is hiding the Edit button enough?", "No. The view must also check the owner.")])
