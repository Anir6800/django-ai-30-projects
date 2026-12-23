from rest_framework import serializers

from teams.models import Invite, Profile, ProjectIdea, Skill


class SkillSerializer(serializers.ModelSerializer):
    class Meta:
        model = Skill
        fields = ["id", "name", "category"]


class IdeaSerializer(serializers.ModelSerializer):
    skills = serializers.SlugRelatedField("name", many=True, read_only=True)

    class Meta:
        model = ProjectIdea
        fields = ["id", "title", "topic", "summary", "skills", "created_at"]


class InviteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Invite
        fields = ["id", "idea", "person", "message", "score", "covers", "status", "created_at"]
        read_only_fields = ["score", "covers", "status"]
        validators = []  # send_invite checks for an old invite

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        user = self.context["request"].user
        # Users can invite only for their own ideas, and only open profiles.
        self.fields["idea"].queryset = ProjectIdea.objects.filter(owner=user)
        self.fields["person"].queryset = Profile.objects.filter(is_open=True).exclude(user=user)
