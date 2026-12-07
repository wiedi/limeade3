from .base import RedisTestCase


class MailAPITests(RedisTestCase):
	def test_account_unique(self):
		res1 = self.client.post(
			"/mail/account/",
			{"name": "alice", "domain": "example.com", "password": "pw1"},
			format="json",
		)
		self.assertEqual(res1.status_code, 201)

		res2 = self.client.post(
			"/mail/account/",
			{"name": "ALICE", "domain": "Example.com", "password": "pw2"},
			format="json",
		)
		self.assertEqual(res2.status_code, 400)

		self.assertEqual(self.r.zcard("mail.account:idx:domain:example.com"), 1)
