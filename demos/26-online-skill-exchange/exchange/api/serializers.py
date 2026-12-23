from rest_framework import serializers

from exchange.models import ExchangeRequest, Profile, Skill


class SkillSerializer(serializers.ModelSerializer):
    class Meta:
        model = Skill
        fields = ["id", "name", "category", "description", "first_session"]


class RequestSerializer(serializers.ModelSerializer):
    text = serializers.CharField(max_length=1000, write_only=True)

    class Meta:
        model = ExchangeRequest
        fields = ["id", "sender", "receiver", "text", "sender_teaches", "receiver_teaches",
                  "score", "status", "created_at"]
        read_only_fields = ["sender", "sender_teaches", "receiver_teaches", "score", "status"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        user = self.context["request"].user
        # Only students who agreed to be found can receive a request.
        self.fields["receiver"].queryset = Profile.objects.filter(is_open=True).exclude(user=user)
