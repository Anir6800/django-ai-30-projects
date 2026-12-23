from rest_framework import serializers

from books.models import MOODS, Book, Reading, Suggestion


class BookSerializer(serializers.ModelSerializer):
    class Meta:
        model = Book
        fields = ["id", "title", "author", "genre", "moods", "year", "description"]


class ReadingSerializer(serializers.ModelSerializer):
    class Meta:
        model = Reading
        fields = ["id", "book", "status", "rating"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Users can choose only the books that they can see.
        self.fields["book"].queryset = Book.objects.visible_to(self.context["request"].user)

    def validate(self, data):
        user, old = self.context["request"].user, self.instance
        status = data.get("status", old.status if old else "want")
        rating = data.get("rating", old.rating if old else None)
        if rating and status != "finished":
            raise serializers.ValidationError("You can rate a book only after you finish it.")
        book = data.get("book")
        if book and user.readings.filter(book=book).exclude(pk=old.pk if old else None).exists():
            raise serializers.ValidationError("This book is already on your list.")
        return data


class SuggestionSerializer(serializers.ModelSerializer):
    moods = serializers.MultipleChoiceField(choices=MOODS)

    class Meta:
        model = Suggestion
        fields = ["id", "moods", "genre", "items", "note", "note_source", "created_at"]
        read_only_fields = ["items", "note", "note_source"]
