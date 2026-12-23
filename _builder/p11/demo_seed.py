from django.contrib.auth.models import User
from django.core.files.base import File
from captions.models import Post, Topic
from captions.services.photos import make_copy, open_photo
from captions.services.suggestions import make_suggestion, use_caption

user = User.objects.create_user("demo", password="demo-pass-123")
for file_name, title, topic, mood, use in [
    ("food", "Sunday lunch at home", "Food", "happy", 0), ("beach", "Our boat trip", "Travel", "calm", 2),
    ("sunset", "Top of the hill", "Nature", "proud", 0), ("sunset", "Evening walk", "Nature", "calm", None),
]:
    post = Post(owner=user, title=title, topic=Topic.objects.get(name=topic), mood=mood)
    with open(f"samples/{file_name}.jpg", "rb") as f:
        post.photo.save("photo.jpg", make_copy(open_photo(File(f))))
    suggestion = make_suggestion(post)
    if use is not None:
        use_caption(suggestion, use)
