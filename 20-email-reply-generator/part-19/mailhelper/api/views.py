from rest_framework import mixins, viewsets

from mailhelper.models import EmailTemplate
from mailhelper.services.reply_writer import run_reply

from .serializers import EmailTemplateSerializer, ReplySerializer


class EmailTemplateViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = EmailTemplateSerializer

    def get_queryset(self):
        return EmailTemplate.objects.visible_to(self.request.user)


class ReplyViewSet(mixins.CreateModelMixin, mixins.DestroyModelMixin,
                   viewsets.ReadOnlyModelViewSet):
    serializer_class = ReplySerializer

    def get_queryset(self):
        return self.request.user.replies.all()

    def perform_create(self, serializer):
        serializer.instance = run_reply(self.request.user, **serializer.validated_data)
