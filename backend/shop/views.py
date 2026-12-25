import json
from decimal import Decimal
from django.db import transaction
from django.http import JsonResponse
from django.core.validators import validate_email
from django.core.exceptions import ValidationError
from django.conf import settings
from django.views.decorators.http import require_GET, require_POST
from django.views.decorators.csrf import csrf_exempt, ensure_csrf_cookie
from .models import Category, CategoryGroupImage, Product, Order, OrderLine, StoreSettings

@require_GET
@ensure_csrf_cookie
def products(request):
    categories = [
        {"id": c.pk, "name": c.name, "slug": c.slug, "group": c.group, "group_label": c.get_group_display(),
         "image": c.image_file.url if c.image_file else ""}
        for c in Category.objects.all()
    ]
    items = []
    basic_swatches = {
        "noir": "#191919", "blanc": "#f6f1eb", "écru": "#eee5d8", "ecru": "#eee5d8",
        "beige": "#c8aa91", "camel": "#ad805c", "chocolat": "#553b32", "marron": "#694b3e",
        "rose": "#d8a9ad", "bordeaux": "#713746", "rouge": "#a13d49", "bleu": "#7894ae",
        "vert": "#82927b", "gris": "#999594", "taupe": "#9b8478", "mauve": "#aa919f",
    }
    for p in Product.objects.filter(active=True).select_related("category").order_by("id"):
        color_values = p.available_colors or ([p.color] if p.color else [])
        colors = []
        for raw in color_values:
            if "|" in raw:
                name, swatch = raw.split("|", 1)
                colors.append({"name": name.strip(), "swatch": swatch.strip()})
            else:
                colors.append({"name": raw, "swatch": basic_swatches.get(raw.casefold().strip(), "#b7a69b")})
        available_sizes = [{"name": size, "available": True} for size in (p.available_sizes or [])]
        unavailable_sizes = [{"name": size, "available": False} for size in (p.unavailable_sizes or [])
                             if size not in (p.available_sizes or [])]
        items.append({
            "id": p.pk, "name": p.name, "category": p.category.name,
            "category_slug": p.category.slug, "group": p.category.group,
            "color": p.color, "price": p.price,
            "colors": colors,
            "sizes": available_sizes + unavailable_sizes,
            "image": p.image_file.url if p.image_file else p.image,
            "images": [
                {"id": image.pk, "color": image.color,
                 "url": image.image_file.url if image.image_file else "", "position": image.position}
                for image in p.images.all()
            ],
            "description": p.description,
        })
    group_images = {image.group: image.image_file.url for image in CategoryGroupImage.objects.all() if image.image_file}
    return JsonResponse({"products": items, "categories": categories, "group_images": group_images,
                         "delivery_fee": StoreSettings.current().delivery_fee})

@require_POST
@csrf_exempt
@transaction.atomic
def create_order(request):
    origin = request.headers.get("Origin", "").rstrip("/")
    if origin not in settings.CORS_ALLOWED_ORIGINS or request.headers.get("X-Storefront-Request") != "dream-story-v1":
        return JsonResponse({"error": "Origine de la requête invalide."}, status=403)
    try:
        data = json.loads(request.body)
        name = data["name"].strip()
        email = data["email"].strip()
        phone = data["phone"].strip()
        address = data["address"].strip()
        lines = data["items"]
        digits = "".join(ch for ch in phone if ch.isdigit())
        if (not name or len(name) > 120 or not address or len(address) > 2000
                or len(phone) > 30 or len(digits) < 7 or len(digits) > 15
                or any(ch not in "+0123456789 ()-." for ch in phone)):
            raise ValueError
        validate_email(email)
        if not isinstance(lines, list) or not 1 <= len(lines) <= 50:
            raise ValueError
        quantities = {}
        for line in lines:
            product_id, quantity = line["id"], line["quantity"]
            if type(product_id) is not int or type(quantity) is not int or not 1 <= quantity <= 20:
                raise ValueError
            color, size = line.get("color", ""), line.get("size", "")
            if not isinstance(color, str) or not isinstance(size, str) or len(color) > 80 or len(size) > 40:
                raise ValueError
            quantities[(product_id, color, size)] = quantities.get((product_id, color, size), 0) + quantity
            if quantities[(product_id, color, size)] > 20:
                raise ValueError
        products_by_id = Product.objects.in_bulk({key[0] for key in quantities})
        if len(products_by_id) != len({key[0] for key in quantities}) or any(not p.active for p in products_by_id.values()):
            raise ValueError
        for product_id, color, size in quantities:
            product = products_by_id[product_id]
            colors = product.available_colors or ([product.color] if product.color else [])
            colors = [item.split("|", 1)[0].strip() for item in colors]
            if colors and color not in colors:
                raise ValueError
            if product.available_sizes and size not in product.available_sizes:
                raise ValueError
        if any(sum(qty for key, qty in quantities.items() if key[0] == product_id) > 20
               for product_id in products_by_id):
            raise ValueError
    except (ValueError, TypeError, KeyError, AttributeError, ValidationError):
        return JsonResponse({"error": "Veuillez vérifier les informations de commande."}, status=400)
    subtotal = sum((products_by_id[key[0]].price * qty for key, qty in quantities.items()), Decimal("0"))
    delivery_fee = StoreSettings.current().delivery_fee
    total = subtotal + delivery_fee
    order = Order.objects.create(name=name, email=email, phone=phone, address=address,
                                 delivery_fee=delivery_fee, total=total)
    OrderLine.objects.bulk_create([
        OrderLine(order=order, product=products_by_id[key[0]], quantity=qty, unit_price=products_by_id[key[0]].price,
                  chosen_color=key[1], chosen_size=key[2])
        for key, qty in quantities.items()
    ])
    return JsonResponse({"id": order.pk, "subtotal": subtotal, "delivery_fee": delivery_fee,
                         "total": total}, status=201)
