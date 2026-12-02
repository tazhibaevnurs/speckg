from django.contrib.sitemaps import Sitemap
from django.urls import reverse


class StaticSitemap(Sitemap):
    def items(self):
        return [
            "pages:home",
            "catalog:list",
            "pages:faw",
            "pages:why_kg",
            "pages:services",
            "pages:about",
            "pages:faq",
            "pages:contacts",
            "pages:privacy",
        ]

    def location(self, item):
        return reverse(item)

    def changefreq(self, item):
        if item == "pages:privacy":
            return "yearly"
        if item in {"pages:about", "pages:contacts"}:
            return "monthly"
        return "weekly"

    def priority(self, item):
        return {
            "pages:home": 1.0,
            "catalog:list": 0.9,
            "pages:faw": 0.8,
            "pages:why_kg": 0.8,
            "pages:services": 0.8,
            "pages:faq": 0.7,
            "pages:about": 0.6,
            "pages:contacts": 0.6,
            "pages:privacy": 0.2,
        }.get(item, 0.5)
