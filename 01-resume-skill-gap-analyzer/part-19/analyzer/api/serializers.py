from rest_framework import serializers

from analyzer.models import Analysis, JobDescription, Resume, Skill


class SkillSerializer(serializers.ModelSerializer):
    class Meta:
        model = Skill
        fields = ["id", "name", "category"]


class JobSerializer(serializers.ModelSerializer):
    class Meta:
        model = JobDescription
        fields = ["id", "title", "company", "description", "created_at"]


class AnalysisSerializer(serializers.ModelSerializer):
    class Meta:
        model = Analysis
        fields = ["id", "resume", "job", "score", "matched", "missing", "extra",
                  "advice", "advice_source", "created_at"]
        read_only_fields = ["score", "matched", "missing", "extra", "advice", "advice_source"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        user = self.context["request"].user
        # Users can choose only their own resumes and the jobs they can see.
        self.fields["resume"].queryset = Resume.objects.filter(owner=user)
        self.fields["job"].queryset = JobDescription.objects.visible_to(user)
