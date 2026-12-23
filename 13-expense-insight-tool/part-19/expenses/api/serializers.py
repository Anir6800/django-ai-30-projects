from rest_framework import serializers

from expenses.models import Expense, Report


class ExpenseSerializer(serializers.ModelSerializer):
    class Meta:
        model = Expense
        fields = ["id", "note", "category", "amount", "date"]


class ReportSerializer(serializers.ModelSerializer):
    class Meta:
        model = Report
        fields = ["id", "month", "data", "tips", "source", "created_at"]
        read_only_fields = ["data", "tips", "source"]

    def validate_month(self, value):
        user = self.context["request"].user
        if not user.expenses.filter(date__year=value.year, date__month=value.month).exists():
            raise serializers.ValidationError("You have no expenses in this month.")
        return value.replace(day=1)
