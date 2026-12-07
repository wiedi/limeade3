from rest_framework import serializers

from .models import Account, Alias


class AccountSerializer(serializers.ModelSerializer):
	id = serializers.CharField(source="email", read_only=True)
	name = serializers.RegexField(r"^[^@]+$")

	class Meta:
		model = Account
		fields = [
			"id",
			"name",
			"domain",
			"password",
			"submission_disabled",
			"subaddress_extension",
			"spoofing_whitelist",
		]
		extra_kwargs = {
			"spoofing_whitelist": {
				"required": False,
				"allow_blank": True,
				"default": "",
			},
		}

	def validate_name(self, value):
		return value.strip().lower()

	def validate_domain(self, value):
		return value.strip().lower()

	def create(self, validated_data):
		password = validated_data.pop("password", "")
		account = Account(**validated_data)
		account.set_password(password)
		account.save()
		return account


class AccountPasswordSerializer(serializers.ModelSerializer):
	class Meta:
		model = Account
		fields = ["password"]

	def update(self, instance, validated_data):
		instance.set_password(validated_data["password"])
		instance.save()
		return instance


class AccountUpdateSpoofingWhitelistSerializer(serializers.ModelSerializer):
	class Meta:
		model = Account
		fields = ["spoofing_whitelist"]
		extra_kwargs = {
			"spoofing_whitelist": {
				"required": False,
				"allow_blank": True,
				"default": "",
			},
		}


class AliasSerializer(serializers.ModelSerializer):
	id = serializers.CharField(source="email", read_only=True)
	name = serializers.RegexField(r"^[^@]+$")

	def validate_name(self, value):
		return value.strip().lower()

	def validate_domain(self, value):
		return value.strip().lower()

	class Meta:
		model = Alias
		fields = ["id", "name", "domain", "to"]


class AliasUpdateSerializer(serializers.ModelSerializer):
	class Meta:
		model = Alias
		fields = ["to"]
