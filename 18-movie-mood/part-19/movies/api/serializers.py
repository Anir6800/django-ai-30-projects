from rest_framework import serializers

from movies.models import MOODS, Movie, Pick, WatchItem


class MovieSerializer(serializers.ModelSerializer):
    class Meta:
        model = Movie
        fields = ["id", "title", "genre", "moods", "language", "minutes",
                  "year", "description"]


class WatchItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = WatchItem
        fields = ["id", "movie", "status", "rating"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Users can choose only the films that they can see.
        self.fields["movie"].queryset = Movie.objects.visible_to(self.context["request"].user)

    def validate(self, data):
        user, old = self.context["request"].user, self.instance
        status = data.get("status", old.status if old else "want")
        rating = data.get("rating", old.rating if old else None)
        if rating and status != "watched":
            raise serializers.ValidationError("You can rate a film only after you watch it.")
        movie = data.get("movie")
        others = user.watchlist.exclude(pk=old.pk if old else None)
        if movie and others.filter(movie=movie).exists():
            raise serializers.ValidationError("This film is already on your list.")
        return data


class PickSerializer(serializers.ModelSerializer):
    moods = serializers.MultipleChoiceField(choices=MOODS)

    class Meta:
        model = Pick
        fields = ["id", "moods", "genre", "language", "max_minutes",
                  "items", "source", "created_at"]
        read_only_fields = ["items", "source"]
