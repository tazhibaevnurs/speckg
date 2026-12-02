from django.db import connection
from django.http import JsonResponse
from django.shortcuts import render
from django.urls import reverse
from django.views.generic import TemplateView

from catalog.models import Vehicle
from leads.forms import LeadForm

from .models import Document, FAQ


def _trail(*parts):
    items = [("Главная", reverse("pages:home")), *parts]
    return [{"name": name, "url": url} for name, url in items]


class HomeView(TemplateView):
    template_name = "pages/home.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        vehicles = (
            Vehicle.objects.filter(is_published=True, is_featured=True)
            .select_related("brand", "category")[:12]
        )
        ctx.update(
            {
                "vehicles": vehicles,
                "lead_form": LeadForm(),
                "meta_title": "SPEC-KG — коммерческая техника из Кыргызстана для РФ и СНГ",
                "meta_description": (
                    "Официальный дилер FAW в Бишкеке: грузовики и спецтехника, учёт в КР "
                    "и пакет под ключ. Цена ниже дилерской РФ, машины в наличии."
                ),
            }
        )
        return ctx


class FAWView(TemplateView):
    template_name = "pages/faw.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update(
            {
                "faw_vehicles": Vehicle.objects.filter(
                    is_published=True, brand__slug="faw"
                ).select_related("brand", "category")[:8],
                "breadcrumbs": _trail(("FAW", reverse("pages:faw"))),
                "meta_title": "FAW Jiefang — официальный дилер SPEC-KG в Кыргызстане",
                "meta_description": (
                    "История FAW, линейки J6, JH6, JK6, J7, HanV, Tiger. "
                    "Официальные поставки через дилера SPEC-KG в Бишкеке, сервис и запчасти."
                ),
            }
        )
        return ctx


class WhyKGView(TemplateView):
    template_name = "pages/why_kg.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update(
            {
                "breadcrumbs": _trail(("Почему Кыргызстан", reverse("pages:why_kg"))),
                "meta_title": "Почему Кыргызстан — техника на кыргызских номерах | SPEC-KG",
                "meta_description": (
                    "Экономия за счёт оформления в Кыргызстане, цена ниже дилерской РФ, "
                    "ЕАЭС без таможенной границы, техника в наличии. Справочное сравнение, "
                    "не юридическая гарантия."
                ),
            }
        )
        return ctx


class ServicesView(TemplateView):
    template_name = "pages/services.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update(
            {
                "breadcrumbs": _trail(("Услуги", reverse("pages:services"))),
                "meta_title": "Пакет под ключ — подбор, учёт КР, доставка | SPEC-KG",
                "meta_description": (
                    "Подбор техники, договор и оплата, регистрация в КР и кыргызские номера, "
                    "страховка, доставка в РФ или самовывоз в Бишкеке. Лизинг по запросу."
                ),
            }
        )
        return ctx


class AboutView(TemplateView):
    template_name = "pages/about.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update(
            {
                "breadcrumbs": _trail(("О компании", reverse("pages:about"))),
                "meta_title": "О компании SPEC-KG — Бишкек, официальный дилер FAW",
                "meta_description": (
                    "SPEC-KG в Бишкеке помогает гражданам и бизнесу РФ и клиентам КР "
                    "купить коммерческую и спецтехнику и оформить пакет под ключ."
                ),
            }
        )
        return ctx


class DocumentsView(TemplateView):
    template_name = "pages/documents.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update(
            {
                "documents": Document.objects.all(),
                "breadcrumbs": _trail(("Документы", reverse("pages:documents"))),
                "meta_robots": "noindex, follow",
                "meta_title": "Документы — SPEC-KG",
                "meta_description": "Сканы документов SPEC-KG появятся на этой странице позже.",
            }
        )
        return ctx


class FAQView(TemplateView):
    template_name = "pages/faq.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update(
            {
                "faqs": FAQ.objects.filter(is_published=True),
                "breadcrumbs": _trail(("Вопросы и ответы", reverse("pages:faq"))),
                "meta_title": "Вопросы и ответы — техника, учёт КР, доставка | SPEC-KG",
                "meta_description": (
                    "Утильсбор, кыргызские номера, доставка в РФ, сроки, б/у, юрлицо в КР, "
                    "гарантия FAW. Информационные ответы, не юридическая консультация."
                ),
            }
        )
        return ctx


class ContactsView(TemplateView):
    template_name = "pages/contacts.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update(
            {
                "breadcrumbs": _trail(("Контакты", reverse("pages:contacts"))),
                "meta_title": "Контакты SPEC-KG в Бишкеке — Telegram и WhatsApp",
                "meta_description": (
                    "Офис и склад в Бишкеке. Заявки в Telegram и WhatsApp ежедневно 24/7. "
                    "Представительства в РФ нет."
                ),
            }
        )
        return ctx


class PrivacyView(TemplateView):
    template_name = "pages/privacy.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update(
            {
                "breadcrumbs": _trail(("Политика", reverse("pages:privacy"))),
                "meta_title": "Политика конфиденциальности — SPEC-KG",
                "meta_description": "Как SPEC-KG обрабатывает заявки и контактные данные.",
            }
        )
        return ctx


def health(request):
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
    except Exception:
        return JsonResponse(
            {"status": "degraded", "checks": {"database": "error"}},
            status=503,
        )
    return JsonResponse({"status": "ok", "checks": {"database": "ok"}})


def page_not_found(request, exception):
    return render(
        request,
        "pages/404.html",
        {"meta_title": "Страница не найдена — SPEC-KG", "meta_robots": "noindex, follow"},
        status=404,
    )


def server_error(request):
    return render(
        request,
        "pages/500.html",
        {"meta_title": "Ошибка сервера — SPEC-KG", "meta_robots": "noindex, follow"},
        status=500,
    )
