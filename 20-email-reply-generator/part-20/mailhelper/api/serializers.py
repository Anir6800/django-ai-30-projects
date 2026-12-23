from rest_framework import serializers

from mailhelper.models import EmailTemplate, Reply


class EmailTemplateSerializer(serializers.ModelSerializer):
    class Meta:
        model = EmailTemplate
        fields = ["id", "name", "intent", "body", "created_at"]


class ReplySerializer(serializers.ModelSerializer):
    class Meta:
        model = Reply
        fields = ["id", "email", "subject", "text", "intent", "words", "template_name",
                  "source", "created_at"]
        read_only_fields = ["subject", "text", "intent", "words", "template_name",
                            "source"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Users can choose only their own emails.
        self.fields["email"].queryset = self.context["request"].user.received_emails.all()
