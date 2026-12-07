from urllib.parse import urlparse

import requests
from django.core.management.base import BaseCommand
from django.db import transaction

from mail.models import Account, Alias
from mail.serializers import AccountSerializer, AliasSerializer


class Command(BaseCommand):
	help = "Import Account and Alias data from HTTP hosted JSON files"

	def add_arguments(self, parser):
		parser.add_argument("urls", nargs="+", help="<url> [url ...]")

	def handle(self, *args, **options):
		datas = []
		for url in options["urls"]:
			try:
				resp = requests.get(url, timeout=30)
				resp.raise_for_status()
				datas += [resp.json()]
			except Exception as e:
				print(f"failed to load: {urlparse(url).hostname}")
				print(str(e))
				return

		with transaction.atomic():
			for data in datas:
				for domain in data.keys():
					domain_clean = domain.strip().lower()
					# account
					Account.objects.filter(domain=domain_clean).delete()
					for a in data[domain].get("account", []):
						a["domain"] = domain_clean
						acc = AccountSerializer(data=a)
						if acc.is_valid():
							acc.save()
					# alias
					Alias.objects.filter(domain=domain_clean).delete()
					for a in data[domain].get("alias", []):
						a["domain"] = domain_clean
						alias = AliasSerializer(data=a)
						if alias.is_valid():
							alias.save()
