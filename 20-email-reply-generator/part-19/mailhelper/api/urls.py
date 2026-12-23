from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register("templates", views.EmailTemplateViewSet, basename="api-email_template")
router.register("replies", views.ReplyViewSet, basename="api-reply")

urlpatterns = router.urls
