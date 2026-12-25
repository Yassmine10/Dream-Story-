from django.conf import settings


def shop_frontend(request):
    return {"SHOP_FRONTEND_URL": settings.SHOP_FRONTEND_URL}
