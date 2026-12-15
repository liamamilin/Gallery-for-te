"""Django forms：校验与 cleaned_data。"""
from __future__ import annotations

import django
from django import forms
from django.conf import settings


def configure() -> None:
    if settings.configured:
        return
    settings.configure(
        DEBUG=True,
        SECRET_KEY="gallery-formal-only-not-for-prod",
        USE_I18N=False,
    )
    django.setup()


class ItemForm(forms.Form):
    title = forms.CharField(max_length=40)
    qty = forms.IntegerField(min_value=1)


def main() -> None:
    configure()
    good = ItemForm({"title": "Demo", "qty": "3"})
    print("ok", good.is_valid(), "title", good.cleaned_data["title"])
    assert good.cleaned_data["qty"] == 3
    bad = ItemForm({"title": "", "qty": "0"})
    print("ok", bad.is_valid())
    assert not bad.is_valid()
    print("PASS")


if __name__ == "__main__":
    main()
