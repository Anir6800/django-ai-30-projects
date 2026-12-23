from rest_framework import serializers

from journal.models import Activity, Entry, Reflection
from journal.services.safety import needs_help


class ActivitySerializer(serializers.ModelSerializer):
    class Meta:
        model = Activity
        fields = ["id", "title", "steps", "minutes"]


class ReflectionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Reflection
        fields = ["id", "text", "source", "created_at"]


class EntrySerializer(serializers.ModelSerializer):
    needs_help = serializers.SerializerMethodField()
    reflections = ReflectionSerializer(many=True, read_only=True)
    feelings = serializers.MultipleChoiceField(choices=Entry.FEELINGS, required=False)

    class Meta:
        model = Entry
        fields = ["id", "date", "mood", "feelings", "text", "needs_help", "reflections"]

    def get_needs_help(self, entry):
        """An app that uses this API must show the help contacts when this is true."""
        return needs_help(entry.text)

    def validate_feelings(self, value):
        return sorted(value)  # a set cannot be saved as JSON
