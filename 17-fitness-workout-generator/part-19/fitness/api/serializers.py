from rest_framework import serializers

from fitness.models import Exercise, Plan, WorkoutLog


class ExerciseSerializer(serializers.ModelSerializer):
    avoid_for = serializers.MultipleChoiceField(choices=Exercise.LIMITS, required=False)
    minutes = serializers.IntegerField(min_value=1, max_value=10)

    class Meta:
        model = Exercise
        fields = ["id", "name", "muscle", "level", "equipment", "minutes",
                  "low_impact", "avoid_for", "how_to"]

    def validate_avoid_for(self, value):
        return sorted(value)  # a set cannot be saved as JSON


class PlanSerializer(serializers.ModelSerializer):
    class Meta:
        model = Plan
        fields = ["id", "start", "goal", "week", "tips", "source"]
        read_only_fields = fields


class LogSerializer(serializers.ModelSerializer):
    day = serializers.IntegerField(min_value=0, max_value=6)
    date = serializers.DateField(read_only=True)
    minutes = serializers.IntegerField(read_only=True)

    class Meta:
        model = WorkoutLog
        fields = ["day", "effort", "date", "minutes"]
