from django.contrib.auth.models import User
from speaking.models import Phrase
from speaking.services.practice import save_attempt

user = User.objects.create_user("demo", password="demo-pass-123")
for start, said in [
    ("She sells", "she sells shells by the sea"),
    ("The weather is", "the weather is usual beautiful in the february"),
    ("Merci", "merci beaucoup"),
    ("मैं कंप्यूटर", "मैं कंप्यूटर पढ़ता हूँ"),
    ("Hola", "hola como estás"),
    ("Good morning", "good morning how you"),
    ("The weather is", "the weather is usually beautiful in february"),
]:
    save_attempt(user, Phrase.objects.get(text__startswith=start), said)
