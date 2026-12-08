from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlparse

import requests
from django.core.management.base import BaseCommand
from django.db import transaction

from mail.models import Account, Alias, Import
from mail.serializers import AccountSerializer, AliasSerializer


class Command(BaseCommand):
	help = "Import Account and Alias data from HTTP hosted JSON files"

	def add_arguments(self, parser):
		parser.add_argument(
			"urls",
			nargs="*",
			help="<url> [url ...] - if no URLs are provided enabled Imports from the DB are used.",
		)

	def download(self, url, name=None):
		try:
			res = requests.get(url, timeout=30)
			res.raise_for_status()
			return res.json()
		except Exception as e:
			name = name or urlparse(url).hostname or url
			self.stderr.write(f"failed to load {name}: {e}")
			return None

	def import_data(self, data, allowed_domains):
		with transaction.atomic():
			for domain in allowed_domains:
				Account.objects.filter(domain=domain).delete()
				for item in data[domain].get("account", []):
					item["domain"] = domain
					acc = AccountSerializer(data=item)
					if acc.is_valid():
						acc.save()

				Alias.objects.filter(domain=domain).delete()
				for item in data[domain].get("alias", []):
					item["domain"] = domain
					alias = AliasSerializer(data=item)
					if alias.is_valid():
						alias.save()

	def handle_manual_urls(self, *args, **options):
		for url in options["urls"]:
			data = self.download(url)
			if data is None:
				continue
			data_clean = {k.strip().lower(): v for k, v in data.items()}
			self.import_data(data_clean, list(data_clean.keys()))

	def handle_db_imports(self, *args, **options):
		for source in Import.objects.filter(enabled=True):
			data = self.download(source.url, name=source.name)
			if data is None:
				continue

			data_clean = {k.strip().lower(): v for k, v in data.items()}
			domains = list(data_clean.keys())

			with ThreadPoolExecutor(max_workers=16) as pool:
				checks = pool.map(source.check_dns_for_domain, domains)
				results = dict(zip(domains, checks))

			allowed_domains = []
			for domain in domains:
				if results[domain]:
					allowed_domains += [domain]
				else:
					self.stderr.write(
						f"Wrong token. Not updating {domain} for {source.name}"
					)

			self.import_data(data_clean, allowed_domains)

	def handle(self, *args, **options):
		if options["urls"]:
			self.handle_manual_urls(*args, **options)
		else:
			self.handle_db_imports(*args, **options)
