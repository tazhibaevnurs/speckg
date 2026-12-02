from django import template
from django.utils.safestring import mark_safe

from pages.seo import build_structured_data

register = template.Library()


@register.simple_tag(takes_context=True)
def structured_data(context):
    return mark_safe(build_structured_data(context))
