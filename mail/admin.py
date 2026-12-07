from django import forms
from django.contrib import admin

from .models import Account, Alias


class AccountAdminForm(forms.ModelForm):
	new_password = forms.CharField(
		required=False,
		widget=forms.PasswordInput,
	)

	class Meta:
		model = Account
		fields = [
			"name",
			"domain",
			"new_password",
			"submission_disabled",
			"subaddress_extension",
			"spoofing_whitelist",
		]

	def save(self, commit=True):
		account = super().save(commit=False)
		if new_password := self.cleaned_data.get("new_password"):
			account.set_password(new_password)
		if commit:
			account.save()
		return account


@admin.register(Account)
class AccountAdmin(admin.ModelAdmin):
	form = AccountAdminForm
	list_display = ("email", "domain", "submission_disabled", "subaddress_extension")
	list_filter = ("domain", "submission_disabled", "subaddress_extension")
	search_fields = ("name", "domain")


@admin.register(Alias)
class AliasAdmin(admin.ModelAdmin):
	list_display = ("email", "domain", "to")
	list_filter = ("domain",)
	search_fields = ("name", "domain", "to")
