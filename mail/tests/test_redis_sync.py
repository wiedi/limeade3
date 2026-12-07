from unittest.mock import patch

from django.core.management import call_command
from django.db import transaction

from mail.models import Account, Alias

from .base import RedisTestCase


class MailRedisSyncTests(RedisTestCase):
	def test_account_create(self):
		acc = Account(
			name="Alice",
			domain="Example.COM",
			submission_disabled=False,
			subaddress_extension=True,
			spoofing_whitelist="bob@example.com,*@core.io",
		)
		acc.set_password("secret123")
		acc.save()

		obj_key = "mail.account:obj:alice@example.com"
		self.assertEqual(self.r.type(obj_key), "hash")
		self.assertEqual(
			self.r.hgetall(obj_key),
			{
				"password": acc.password,
				"submission_disabled": "0",
				"subaddress_extension": "1",
				"spoofing_whitelist": "bob@example.com,*@core.io",
			},
		)
		self.assertTrue(acc.password.startswith("$6$"))

		idx_key = "mail.account:idx:domain:example.com"
		self.assertEqual(self.r.type(idx_key), "zset")
		self.assertEqual(self.r.zcard(idx_key), 1)
		self.assertEqual(self.r.zrange(idx_key, 0, -1), ["alice@example.com"])

	def test_prehashed_password(self):
		existing_hash = "$6$rounds=5000$saltsaltsalt$hashedvalue"
		acc = Account(name="alice", domain="example.com")
		acc.set_password(existing_hash)
		acc.save()

		self.assertEqual(
			self.r.hget("mail.account:obj:alice@example.com", "password"), existing_hash
		)

	def test_account_delete(self):
		with transaction.atomic():
			a1 = Account.objects.create(
				name="alice", domain="example.com", password="$6$x"
			)
			a2 = Account.objects.create(name="bob", domain="example.com", password="$6$y")

		self.assertEqual(self.r.zcard("mail.account:idx:domain:example.com"), 2)

		a1.delete()

		self.assertFalse(self.r.exists("mail.account:obj:alice@example.com"))
		self.assertTrue(self.r.exists("mail.account:obj:bob@example.com"))
		self.assertEqual(self.r.zcard("mail.account:idx:domain:example.com"), 1)
		self.assertEqual(
			self.r.zrange("mail.account:idx:domain:example.com", 0, -1),
			["bob@example.com"],
		)

		a2.delete()

		self.assertFalse(self.r.exists("mail.account:idx:domain:example.com"))
		self.assertEqual(self.r.zcard("mail.account:idx:domain:example.com"), 0)

	def test_account_rename(self):
		acc = Account.objects.create(
			name="alice", domain="old.example.com", password="$6$x"
		)

		acc.name = "alice.new"
		acc.domain = "new.example.com"
		acc.save()

		self.assertFalse(self.r.exists("mail.account:obj:alice@old.example.com"))
		self.assertEqual(self.r.zcard("mail.account:idx:domain:old.example.com"), 0)
		self.assertTrue(self.r.exists("mail.account:obj:alice.new@new.example.com"))
		self.assertEqual(
			self.r.zrange("mail.account:idx:domain:new.example.com", 0, -1),
			["alice.new@new.example.com"],
		)

	def test_alias_and_catchall_keys(self):
		with transaction.atomic():
			Alias.objects.create(
				name="info", domain="example.com", to="alice@example.com"
			)
			Alias.objects.create(
				name="*", domain="example.com", to="catchall@example.org"
			)

		self.assertEqual(
			self.r.hget("mail.alias:obj:info@example.com", "to"), "alice@example.com"
		)
		self.assertEqual(
			self.r.hget("mail.alias:obj:*@example.com", "to"), "catchall@example.org"
		)
		self.assertEqual(self.r.type("mail.alias:idx:domain:example.com"), "zset")
		self.assertEqual(self.r.zcard("mail.alias:idx:domain:example.com"), 2)

	def test_import(self):
		Account.objects.create(name="old", domain="example.com", password="$6$old")

		with patch("mail.management.commands.import.requests.get") as mock_get:
			mock_get.return_value.json.return_value = {
				"example.com": {
					"account": [{"name": "fresh", "password": "$6$new"}],
					"alias": [{"name": "info", "to": "fresh@example.com"}],
				}
			}
			call_command("import", "https://example.invalid/export.json")

		self.assertFalse(self.r.exists("mail.account:obj:old@example.com"))
		self.assertEqual(
			self.r.hget("mail.account:obj:fresh@example.com", "password"), "$6$new"
		)
		self.assertEqual(
			self.r.hget("mail.alias:obj:info@example.com", "to"), "fresh@example.com"
		)
		self.assertEqual(self.r.zcard("mail.account:idx:domain:example.com"), 1)
		self.assertEqual(self.r.zcard("mail.alias:idx:domain:example.com"), 1)
