from rest_framework import mixins, viewsets

from expenses.models import Expense
from expenses.services.reports import run_report

from .serializers import ExpenseSerializer, ReportSerializer


class ExpenseViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = ExpenseSerializer

    def get_queryset(self):
        return Expense.objects.visible_to(self.request.user)


class ReportViewSet(mixins.CreateModelMixin, mixins.DestroyModelMixin,
                   viewsets.ReadOnlyModelViewSet):
    serializer_class = ReportSerializer

    def get_queryset(self):
        return self.request.user.reports.all()

    def perform_create(self, serializer):
        serializer.instance = run_report(self.request.user, **serializer.validated_data)
