from django.utils import timezone
from rest_framework import serializers

from pets.models import Pet, Reminder


class PetSerializer(serializers.ModelSerializer):
    age = serializers.ReadOnlyField()

    class Meta:
        model = Pet
        fields = ["id", "name", "species", "breed", "birth_date", "age", "weight", "notes"]

    def validate_birth_date(self, birth_date):
        if birth_date > timezone.localdate():
            raise serializers.ValidationError("The birthday cannot be in the future.")
        return birth_date

    def validate_weight(self, weight):
        if not 0 < weight <= 120:
            raise serializers.ValidationError("The weight must be more than 0 and at most 120 kg.")
        return weight


class ReminderSerializer(serializers.ModelSerializer):
    group = serializers.ReadOnlyField()

    class Meta:
        model = Reminder
        fields = ["id", "pet", "kind", "title", "due_at", "repeat", "group"]

    def validate_pet(self, pet):
        # Without this check, a user could add reminders to a pet of another person.
        if pet.owner != self.context["request"].user:
            raise serializers.ValidationError("This is not your pet.")
        return pet
