import os
from pathlib import Path

from django.conf import settings
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from django.db import transaction

from catalog.models import Brand, Category, Vehicle
from catalog.seed_vehicles import VEHICLES
from pages.models import Document, FAQ


BRANDS = [
    ("FAW", "faw", True, "Официальный дилер в КР. Флагман каталога.", 1),
    ("Shacman", "shacman", False, "Тягачи, самосвалы, миксеры и шасси с КМУ.", 2),
    ("Howo", "howo", False, "Sinotruk: самосвалы, в том числе проверенный б/у.", 3),
    ("SANY", "sany", False, "Экскаваторы, погрузчики, автокраны, миксеры и катки.", 4),
    ("XCMG", "xcmg", False, "Погрузчики, краны, грейдеры и бетононасосы.", 5),
    ("Shantui", "shantui", False, "Бульдозеры SD32 и SD60, погрузчики и грейдеры.", 6),
    ("CAT", "cat", False, "Экскаваторы, погрузчики, бульдозеры и сочленённые самосвалы.", 7),
    ("Zoomlion", "zoomlion", False, "Экскаваторы, автокраны, миксеры и бетононасосы.", 8),
    ("Dongfeng", "dongfeng", False, "Самосвалы и коммерческая техника.", 9),
    ("CIMC", "cimc", False, "Низкорамные тралы под перевозку спецтехники.", 10),
    ("JAC", "jac", False, "Среднетоннажники и коммерция под запрос.", 11),
]

CATEGORIES = [
    ("Тягачи", "tyagachi", 1),
    ("Самосвалы", "samosvaly", 2),
    ("Шасси", "shassi", 3),
    ("Фургоны и рефы", "furgony", 4),
    ("Манипуляторы", "manipulyatory", 5),
    ("Автокраны", "avtokrany", 6),
    ("Миксеры", "miksery", 7),
    ("Тралы", "traly", 8),
    ("Фронтальные погрузчики", "pogruzchiki", 9),
    ("Бульдозеры", "buldozery", 10),
    ("Экскаваторы", "ekskavatory", 11),
    ("Автогрейдеры", "greydery", 12),
    ("Катки", "katki", 13),
    ("Бетононасосы", "betononasosy", 14),
    ("Карьерные самосвалы", "karernye", 15),
    ("Автовозы", "avtovozy", 16),
    ("Цистерны", "cisterny", 17),
    ("КМУ", "kmu", 18),
    ("Автобусы", "avtobusy", 19),
    ("Спецтехника", "spec", 20),
]

DOCUMENTS = [
    ("Свидетельство о регистрации", "Юридический документ компании. Будет загружен."),
    ("Дилерский сертификат FAW", "Подтверждение официального дилерства. Документ будет загружен."),
    ("Образец договора купли-продажи", "Типовая форма. Не оферта, согласовывается индивидуально."),
    ("Образец документов учёта КР", "Пример комплекта постановки на учёт. Не публичная копия чужого учёта."),
]

FAQS = [
    (
        "Что с утильсбором РФ, если техника на кыргызском учёте?",
        "При оформлении и эксплуатации на регистрации Кыргызстана российский коммерческий "
        "утильсбор, который возникает при постановке на учёт в РФ, не начисляется. Это не «обход "
        "налогов» и не гарантия для любой ситуации: если вы позже ставите машину на учёт в России, "
        "применяются правила РФ. Итог зависит от статуса клиента и актуального законодательства. "
        "SPEC-KG не даёт юридическую консультацию.",
    ),
    (
        "Можно ли ездить по России на кыргызских номерах?",
        "КР и РФ входят в ЕАЭС: коммерческая техника перемещается между странами союза без "
        "таможенной границы как внутри союза. Режим эксплуатации, срок пребывания и налоговые "
        "последствия зависят от того, кто собственник, есть ли перевозчик в КР, и от действующих "
        "правил. Мы не обещаем, что «ездишь как на российских номерах». Схему согласуем под вас.",
    ),
    (
        "Как устроена доставка в РФ?",
        "Два базовых варианта: самовывоз со склада в Бишкеке или доставка в согласованный город РФ "
        "своим ходом / тралом — в составе пакета под ключ. Маршрут, страховка на перевозку и сроки "
        "считаются отдельно. Онлайн-оплаты на сайте нет: договор и расчёт — с менеджером.",
    ),
    (
        "Сколько занимает сделка?",
        "Если машина в наличии, подбор и договор занимают дни, не месяцы. Регистрация в КР и "
        "комплект «номера + страховка» зависят от готовности документов клиента и загрузки служб. "
        "Под заказ из КНР срок короче типичной очереди дилера РФ 3–6 месяцев — точную вилку скажем "
        "по конкретной модели.",
    ),
    (
        "Берёте ли проверенный б/у?",
        "Да. Б/у проходит осмотр: рама, кабина, двигатель, коробка, мосты. На сайт не выкладываем "
        "чужие VIN и госномера. Фото с площадки и историю по конкретной машине отправляем в заявке.",
    ),
    (
        "Можно ли открыть юрлицо или перевозчика в КР под парк?",
        "Помогаем с маршрутом: компания в Кыргызстане, постановка техники, дальнейшая работа как "
        "перевозчика по ЕАЭС — в том числе международные рейсы для перевозчика, зарегистрированного "
        "в КР. Это отдельный контур, не «гарантия схемы для всех». Обсуждается индивидуально.",
    ),
    (
        "Какая гарантия на FAW?",
        "На новую технику FAW, поставленную официально, действует заводская гарантия и доступ к "
        "запчастям через дилерский канал SPEC-KG. Срок и покрытие — по сертификату и договору на "
        "конкретную модель. Серый импорт мы не продаём как «официальный FAW».",
    ),
    (
        "Кто ваши клиенты?",
        "Физические лица РФ, ИП РФ, ООО и транспортные компании РФ, а также клиенты КР. "
        "Широкий B2B и частные покупатели. Представительства в России нет: офис и склад — в Бишкеке.",
    ),
    (
        "Есть ли лизинг или рассрочка?",
        "Лизинг и рассрочка — по запросу, через партнёра, не как готовый продукт на сайте. "
        "Если нужна финансовая схема, укажите это в заявке: подберём, что реально доступно под сделку.",
    ),
    (
        "Какие схемы покупки вы показываете?",
        "Три рабочих контура, без навязывания одного: покупка на себя в КР; техника на компании КР "
        "(аренда / управление); лизинг или рассрочка через партнёра. Какая схема уместна — зависит "
        "от вас и законодательства. Сайт носит информационный характер.",
    ),
]


def stock_image(filename: str) -> ContentFile | None:
    path = Path(settings.BASE_DIR) / "static" / "img" / "stock" / filename
    if not path.exists():
        return None
    return ContentFile(path.read_bytes(), name=filename)


class Command(BaseCommand):
    help = "Seed brands, categories, vehicles, documents and FAQ"

    @transaction.atomic
    def handle(self, *args, **options):
        from django.contrib.auth import get_user_model

        User = get_user_model()
        username = os.getenv("DJANGO_SUPERUSER_USERNAME", "admin").strip() or "admin"
        email = os.getenv("DJANGO_SUPERUSER_EMAIL", "").strip()
        password = os.getenv("DJANGO_SUPERUSER_PASSWORD", "").strip()
        existing = User.objects.filter(username=username).first()
        if existing is None and not User.objects.filter(is_superuser=True).exists():
            User.objects.create_superuser(username, email, password or "admin")
            if password:
                self.stdout.write(f"Created superuser {username}")
            else:
                self.stdout.write("Created superuser admin / admin — смените пароль после входа")
        elif existing is not None and password:
            existing.email = email
            existing.is_staff = True
            existing.is_superuser = True
            existing.set_password(password)
            existing.save(update_fields=["email", "is_staff", "is_superuser", "password"])
            self.stdout.write(f"Updated superuser {username}")

        brands = {}
        for name, slug, flagship, desc, order in BRANDS:
            obj, _ = Brand.objects.update_or_create(
                slug=slug,
                defaults={
                    "name": name,
                    "is_flagship": flagship,
                    "short_description": desc,
                    "sort_order": order,
                },
            )
            brands[slug] = obj

        categories = {}
        for name, slug, order in CATEGORIES:
            obj, _ = Category.objects.update_or_create(
                slug=slug, defaults={"name": name, "sort_order": order}
            )
            categories[slug] = obj

        for data in VEHICLES:
            payload = {**data}
            brand = brands[payload.pop("brand")]
            category = categories[payload.pop("category")]
            stock_file = payload.pop("stock_file")
            featured = payload.pop("is_featured", False)
            vehicle, created = Vehicle.objects.update_or_create(
                slug=payload["slug"],
                defaults={
                    **payload,
                    "brand": brand,
                    "category": category,
                    "use_placeholder": False,
                    "is_published": True,
                    "is_featured": featured,
                },
            )
            image = stock_image(stock_file)
            if image:
                if vehicle.main_image:
                    vehicle.main_image.delete(save=False)
                vehicle.main_image.save(f"{vehicle.slug}.jpg", image, save=True)
            status = "created" if created else "updated"
            self.stdout.write(f"  vehicle {status}: {vehicle.name}")

        removed, _ = Vehicle.objects.exclude(slug__in=[item["slug"] for item in VEHICLES]).delete()
        if removed:
            self.stdout.write(f"  removed stale vehicles: {removed}")

        for i, (title, desc) in enumerate(DOCUMENTS, start=1):
            Document.objects.update_or_create(
                title=title,
                defaults={"description": desc, "is_placeholder": True, "sort_order": i},
            )

        FAQ.objects.all().delete()
        for i, (q, a) in enumerate(FAQS, start=1):
            FAQ.objects.create(question=q, answer=a, sort_order=i, is_published=True)

        media = Path(settings.MEDIA_ROOT)
        (media / "vehicles").mkdir(parents=True, exist_ok=True)
        (media / "documents").mkdir(parents=True, exist_ok=True)

        self.stdout.write(self.style.SUCCESS(f"Seed complete: {len(VEHICLES)} vehicles, documents, FAQ."))
