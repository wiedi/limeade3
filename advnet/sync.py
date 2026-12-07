import redis
from django.conf import settings
from django.db import models, transaction


def redis_value(val):
	if isinstance(val, bool):
		return "1" if val else "0"
	if val is None:
		return ""
	return str(val)


class RedisSyncQuerySet(models.QuerySet):
	def delete(self):
		result = super().delete()
		self.model.schedule_redis_rebuild()
		return result


class RedisSyncMixin(models.Model):
	redis_pk_attr = "pk"
	redis_fields = ()
	redis_zset_indexes = ()

	objects = RedisSyncQuerySet.as_manager()

	class Meta:
		abstract = True

	@classmethod
	def schedule_redis_rebuild(cls):
		for entry in transaction.get_connection().run_on_commit:
			if entry[1] == cls.rebuild_redis:
				return
		transaction.on_commit(cls.rebuild_redis)

	@classmethod
	def rebuild_redis(cls):
		prefix = f"{cls._meta.app_label}.{cls._meta.model_name}"

		with redis.Redis.from_url(settings.REDIS_URL, decode_responses=True) as r:
			existing = set(r.scan_iter(f"{prefix}:*", count=1000))
			expected = set()
			pipe = r.pipeline()

			existing_idx = [k for k in existing if k.startswith(f"{prefix}:idx:")]
			if existing_idx:
				pipe.delete(*existing_idx)

			for obj in cls.objects.all():
				pk = str(getattr(obj, cls.redis_pk_attr))
				if cls.redis_fields:
					key = f"{prefix}:obj:{pk}"
					expected.add(key)
					pipe.hset(
						key,
						mapping={
							field: redis_value(getattr(obj, field))
							for field in cls.redis_fields
						},
					)
				for f in cls.redis_zset_indexes:
					key = f"{prefix}:idx:{f}:{getattr(obj, f)}"
					expected.add(key)
					pipe.zadd(key, {pk: 0})

			if to_delete := existing - expected:
				pipe.delete(*to_delete)
			pipe.execute()

	def save(self, *args, **kwargs):
		super().save(*args, **kwargs)
		type(self).schedule_redis_rebuild()

	def delete(self, *args, **kwargs):
		result = super().delete(*args, **kwargs)
		type(self).schedule_redis_rebuild()
		return result
