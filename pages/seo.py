import json

from django.conf import settings
from django.templatetags.static import static
from django.utils.html import strip_tags


def clip(text: str, limit: int) -> str:
    """Collapse whitespace and keep a description inside a search snippet."""
    clean = " ".join(strip_tags(text or "").split())
    if len(clean) <= limit:
        return clean
    cut = clean[: limit - 1].rsplit(" ", 1)[0].rstrip(".,;:—- ")
    return f"{cut}."


def vehicle_title(name: str) -> str:
    suffix = " — купить в Бишкеке | SPEC-KG"
    full = f"{name}{suffix}"
    if len(full) <= 60:
        return full
    room = max(12, 60 - len(suffix))
    short = name[:room].rsplit(" ", 1)[0].rstrip("—- ") or name[:room].rstrip()
    return f"{short}{suffix}"


def absolute(path: str) -> str:
    if path.startswith(("http://", "https://")):
        return path
    if not path.startswith("/"):
        path = f"/{path}"
    return f"{settings.SITE_URL.rstrip('/')}{path}"


def cover_image() -> str:
    return absolute(static("img/og/og-cover.jpg"))


def build_structured_data(context) -> str:
    """JSON-LD that matches visible content: dealer, search, crumbs, product, FAQ."""
    request = context.get("request")
    site = settings.SITE_URL.rstrip("/")
    phone = context.get("contact_phone_tel") or settings.CONTACT_PHONE_TEL
    telegram = context.get("contact_telegram_url") or ""
    nodes = []

    dealer = {
        "@type": "AutoDealer",
        "@id": f"{site}/#dealer",
        "name": "SPEC-KG",
        "url": f"{site}/",
        "image": cover_image(),
        "telephone": phone,
        "address": {
            "@type": "PostalAddress",
            "addressLocality": "Бишкек",
            "addressCountry": "KG",
        },
        "areaServed": ["KG", "RU"],
    }
    if str(telegram).startswith("http"):
        dealer["sameAs"] = [telegram]
    nodes.append(dealer)

    if request is not None and request.path == "/":
        nodes.append(
            {
                "@type": "WebSite",
                "@id": f"{site}/#website",
                "url": f"{site}/",
                "name": "SPEC-KG",
                "inLanguage": "ru",
                "publisher": {"@id": f"{site}/#dealer"},
                "potentialAction": {
                    "@type": "SearchAction",
                    "target": f"{site}/catalog/?q={{search_term_string}}",
                    "query-input": "required name=search_term_string",
                },
            }
        )

    crumbs = context.get("breadcrumbs") or []
    if len(crumbs) >= 2:
        nodes.append(
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {
                        "@type": "ListItem",
                        "position": index,
                        "name": crumb["name"],
                        "item": absolute(crumb["url"]),
                    }
                    for index, crumb in enumerate(crumbs, start=1)
                ],
            }
        )

    vehicle = context.get("vehicle")
    if vehicle is not None and hasattr(vehicle, "brand") and hasattr(vehicle, "get_absolute_url"):
        description = context.get("meta_description") or vehicle.short_specs or vehicle.name
        product = {
            "@type": "Product",
            "name": vehicle.name,
            "description": clip(description, 500),
            "sku": vehicle.slug,
            "brand": {"@type": "Brand", "name": vehicle.brand.name},
            "category": vehicle.category.name,
            "itemCondition": (
                "https://schema.org/UsedCondition"
                if vehicle.condition == vehicle.Condition.USED
                else "https://schema.org/NewCondition"
            ),
            "url": absolute(vehicle.get_absolute_url()),
        }
        image = getattr(vehicle, "main_image", None)
        if image:
            product["image"] = absolute(image.url)
        nodes.append(product)

    faqs = context.get("faqs")
    on_faq = request is not None and request.path.rstrip("/") == "/faq"
    if on_faq and faqs:
        entities = []
        for item in faqs:
            question = " ".join(strip_tags(item.question or "").split())
            answer = " ".join(strip_tags(item.answer or "").split())
            if question and answer:
                entities.append(
                    {
                        "@type": "Question",
                        "name": question,
                        "acceptedAnswer": {"@type": "Answer", "text": answer},
                    }
                )
        if entities:
            nodes.append({"@type": "FAQPage", "mainEntity": entities})

    raw = json.dumps(
        {"@context": "https://schema.org", "@graph": nodes},
        ensure_ascii=False,
        separators=(",", ":"),
    )
    return raw.replace("<", "\\u003c")
