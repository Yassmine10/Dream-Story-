from django import template
from shop.models import Order

register = template.Library()

@register.simple_tag
def new_order_count():
    return Order.objects.filter(status=Order.Status.NEW).count()

@register.simple_tag
def recent_new_orders():
    return Order.objects.filter(status=Order.Status.NEW).order_by("-created_at")[:10]
