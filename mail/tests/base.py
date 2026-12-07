import redis
from django.conf import settings
from django.test import TransactionTestCase, override_settings
from rest_framework.test import APIClient


@override_settings(REDIS_URL=settings.REDIS_URL_TEST)
class RedisTestCase(TransactionTestCase):
	def setUp(self):
		super().setUp()
		self.r = redis.Redis.from_url(settings.REDIS_URL_TEST, decode_responses=True)
		self.r.flushdb()
		self.client = APIClient()

	def tearDown(self):
		self.r.flushdb()
		self.r.close()
		super().tearDown()
