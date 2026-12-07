from rest_framework import mixins, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Account, Alias
from .serializers import (
	AccountPasswordSerializer,
	AccountSerializer,
	AccountUpdateSpoofingWhitelistSerializer,
	AliasSerializer,
	AliasUpdateSerializer,
)


class MailBaseViewSet(
	mixins.ListModelMixin,
	mixins.RetrieveModelMixin,
	mixins.DestroyModelMixin,
	viewsets.GenericViewSet,
):
	lookup_field = "email"
	lookup_value_regex = r"[^/]+"

	def get_queryset(self):
		qs = super().get_queryset()
		if domain := self.request.query_params.get("domain"):
			qs = qs.filter(domain=domain.strip().lower())
		return qs


class MailAccountViewSet(MailBaseViewSet):
	queryset = Account.objects.all()
	serializer_class = AccountSerializer

	def create(self, request):
		serializer = AccountSerializer(data=request.data)
		if serializer.is_valid():
			account = serializer.save()
			return Response(
				AccountSerializer(account).data, status=status.HTTP_201_CREATED
			)
		return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

	@action(
		detail=True,
		methods=[
			"post",
		],
	)
	def set_password(self, request, email=None):
		account = self.get_object()
		serializer = AccountPasswordSerializer(account, data=request.data)
		if serializer.is_valid():
			serializer.save()
			return Response({"status": "password set"})
		else:
			return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

	@action(detail=True, methods=["post"])
	def set_spoofing_whitelist(self, request, email=None):
		account = self.get_object()
		serializer = AccountUpdateSpoofingWhitelistSerializer(account, data=request.data)
		if serializer.is_valid():
			serializer.save()
			return Response({"status": "spoofing_whitelist set"})
		return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

	@action(detail=True, methods=["post"])
	def disable_submission(self, request, email=None):
		account = self.get_object()
		account.submission_disabled = True
		account.save()
		return Response({"status": "submission disabled"})

	@action(detail=True, methods=["post"])
	def enable_submission(self, request, email=None):
		account = self.get_object()
		account.submission_disabled = False
		account.save()
		return Response({"status": "submission enabled"})

	@action(detail=True, methods=["post"])
	def enable_subaddress(self, request, email=None):
		account = self.get_object()
		account.subaddress_extension = True
		account.save()
		return Response({"status": "subaddress extension mode enabled"})

	@action(detail=True, methods=["post"])
	def disable_subaddress(self, request, email=None):
		account = self.get_object()
		account.subaddress_extension = False
		account.save()
		return Response({"status": "subaddress extension mode disabled"})


class MailAliasViewSet(MailBaseViewSet):
	queryset = Alias.objects.all()
	serializer_class = AliasSerializer

	def create(self, request):
		serializer = AliasSerializer(data=request.data)
		if serializer.is_valid():
			alias = serializer.save()
			return Response(AliasSerializer(alias).data, status=status.HTTP_201_CREATED)
		else:
			return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

	def update(self, request, email=None):
		alias = self.get_object()
		serializer = AliasUpdateSerializer(alias, data=request.data)
		if serializer.is_valid():
			alias = serializer.save()
			return Response(AliasSerializer(alias).data, status=status.HTTP_200_OK)
		else:
			return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
