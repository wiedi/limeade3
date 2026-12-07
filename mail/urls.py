from django.urls import include, path
from rest_framework import routers

from mail.views import MailAccountViewSet, MailAliasViewSet

router = routers.DefaultRouter()
router.register(r"account", MailAccountViewSet, basename="mailaccount")
router.register(r"alias", MailAliasViewSet, basename="mailalias")

urlpatterns = [
	path("", include(router.urls)),
]
