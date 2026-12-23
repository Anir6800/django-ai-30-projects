from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register("questions", views.QuestionViewSet, basename="api-question")
router.register("interviews", views.InterviewViewSet, basename="api-interview")
router.register("check-answer", views.CheckAnswerViewSet, basename="api-check")

urlpatterns = router.urls
