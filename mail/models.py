import secrets

import dns.exception
import dns.resolver
from django.conf import settings
from django.db import models
from django.db.models import Value
from django.db.models.functions import Concat
from passlib.context import CryptContext

from advnet.sync import RedisSyncMixin

pwd_context = CryptContext(
	schemes=[
		"sha512_crypt",
	],
	default="sha512_crypt",
)


def generate_token():
	return secrets.token_urlsafe(24)


class Account(RedisSyncMixin):
	name = models.CharField(max_length=255)
	domain = models.CharField(max_length=255, db_index=True)
	email = models.GeneratedField(
		expression=Concat("name", Value("@"), "domain"),
		output_field=models.CharField(max_length=511),
		db_persist=True,
	)
	password = models.CharField(max_length=255)

	submission_disabled = models.BooleanField(default=False)
	subaddress_extension = models.BooleanField(default=False)
	spoofing_whitelist = models.CharField(max_length=512, blank=True, default="")

	redis_pk_attr = "email"
	redis_fields = (
		"password",
		"submission_disabled",
		"subaddress_extension",
		"spoofing_whitelist",
	)
	redis_zset_indexes = ("domain",)

	class Meta:
		ordering = ["email"]
		constraints = [
			models.UniqueConstraint(
				fields=["name", "domain"],
				name="unique_account_name_domain",
				violation_error_message="An account with this name and domain already exists.",
			)
		]

	def __str__(self):
		return self.email or f"{self.name}@{self.domain}"

	def set_password(self, raw_password):
		if pwd_context.identify(raw_password):
			self.password = raw_password
		else:
			self.password = pwd_context.hash(raw_password)

	def save(self, *args, **kwargs):
		self.name = self.name.strip().lower()
		self.domain = self.domain.strip().lower()
		super().save(*args, **kwargs)


class Alias(RedisSyncMixin):
	name = models.CharField(max_length=255)
	domain = models.CharField(max_length=255, db_index=True)
	email = models.GeneratedField(
		expression=Concat("name", Value("@"), "domain"),
		output_field=models.CharField(max_length=511),
		db_persist=True,
	)
	to = models.CharField(max_length=512)

	redis_pk_attr = "email"
	redis_fields = ("to",)
	redis_zset_indexes = ("domain",)

	class Meta:
		ordering = ["email"]
		constraints = [
			models.UniqueConstraint(
				fields=["name", "domain"],
				name="unique_alias_name_domain",
				violation_error_message="An alias with this name and domain already exists.",
			)
		]

	def __str__(self):
		return self.email or f"{self.name}@{self.domain}"

	def save(self, *args, **kwargs):
		self.name = self.name.strip().lower()
		self.domain = self.domain.strip().lower()
		super().save(*args, **kwargs)


class Import(models.Model):
	name = models.CharField(max_length=255, unique=True)
	url = models.URLField(max_length=512, unique=True)
	token = models.CharField(
		max_length=64,
		unique=True,
		default=generate_token,
	)
	enabled = models.BooleanField(default=True)

	class Meta:
		ordering = ["name"]

	def __str__(self):
		return self.name

	def check_dns_for_domain(self, domain):
		qname = f"{settings.IMPORT_DNS_TOKEN_PREFIX}.{domain}"
		try:
			answers = dns.resolver.resolve(qname, "TXT", lifetime=5.0)
		except (dns.resolver.NXDOMAIN, dns.resolver.NoAnswer):
			# allow unclaimed for now
			return True
		except dns.exception.DNSException:
			return False

		for rdata in answers:
			txt_value = "".join(
				part.decode("utf-8", errors="ignore") for part in rdata.strings
			).strip()
			if txt_value == self.token:
				return True

		return False
