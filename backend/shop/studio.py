from functools import wraps
from django.contrib import messages
from django.contrib.auth.views import LoginView
from django.contrib.admin.views.decorators import staff_member_required
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.db.models import ProtectedError, Q
from django.forms import inlineformset_factory
from django.shortcuts import get_object_or_404, redirect, render
from .models import Category, CategoryGroupImage, Product, ProductImage, Order, StoreSettings
from .studio_forms import CategoryForm, CategoryGroupImagesForm, ProductForm, ProductImageForm, OrderStatusForm, DeliverySettingsForm

ProductImageFormSet = inlineformset_factory(
    Product, ProductImage, form=ProductImageForm, extra=1, can_delete=True,
)

def studio_access(permission=None):
    def decorate(view):
        @staff_member_required(login_url="studio:login")
        @wraps(view)
        def wrapped(request, *args, **kwargs):
            if permission and not request.user.has_perm("shop." + permission):
                raise PermissionDenied
            return view(request, *args, **kwargs)
        return wrapped
    return decorate


class StudioLoginView(LoginView):
    template_name = "shop/studio/login.html"
    redirect_authenticated_user = True
    next_page = "/admin/"

def page(request, queryset):
    return Paginator(queryset, 20).get_page(request.GET.get("page"))

def image_url(product):
    return product.image_file.url if product.image_file else product.image

@studio_access()
def dashboard(request):
    can_products = request.user.has_perm("shop.view_product")
    can_categories = request.user.has_perm("shop.view_category")
    can_orders = request.user.has_perm("shop.view_order")
    return render(request, "shop/studio/dashboard.html", {
        "section": "dashboard", "title": "Vue d’ensemble",
        "product_count": Product.objects.count() if can_products else None,
        "visible_count": Product.objects.filter(active=True).count() if can_products else None,
        "category_count": Category.objects.count() if can_categories else None,
        "new_count": Order.objects.filter(status=Order.Status.NEW).count() if can_orders else None,
        "delivery_fee": StoreSettings.current().delivery_fee if request.user.has_perm("shop.change_storesettings") else None,
        "recent_products": Product.objects.select_related("category").order_by("-id")[:6] if can_products else [],
        "recent_orders": Order.objects.order_by("-created_at")[:5] if can_orders else [],
    })

@studio_access("view_product")
def products(request):
    qs = Product.objects.select_related("category").order_by("-id")
    q = request.GET.get("q", "").strip()
    category = request.GET.get("category", "")
    visibility = request.GET.get("visibility", "")
    if q:
        qs = qs.filter(Q(name__icontains=q) | Q(color__icontains=q))
    if category.isdigit():
        qs = qs.filter(category_id=int(category))
    if visibility in ("visible", "hidden"):
        qs = qs.filter(active=visibility == "visible")
    return render(request, "shop/studio/products.html", {"section": "products", "title": "Produits",
        "page": page(request, qs), "categories": Category.objects.all(), "q": q,
        "category_filter": category, "visibility": visibility})

@studio_access("view_product")
def product_detail(request, pk):
    product = get_object_or_404(Product.objects.select_related("category"), pk=pk)
    return render(request, "shop/studio/product_detail.html", {
        "section": "products", "title": product.name, "object": product,
        "images": product.images.all(),
    })

@studio_access()
def product_form(request, pk=None):
    if not request.user.has_perm("shop.change_product" if pk else "shop.add_product"):
        raise PermissionDenied
    obj = get_object_or_404(Product, pk=pk) if pk else None
    instance = obj or Product()
    form = ProductForm(request.POST or None, request.FILES or None, instance=instance)
    image_formset = ProductImageFormSet(request.POST or None, request.FILES or None, instance=instance, prefix="images")
    if request.method == "POST" and form.is_valid() and image_formset.is_valid():
        product = form.save()
        image_formset.instance = product
        image_formset.save()
        messages.success(request, "Produit enregistré.")
        return redirect("studio:products")
    return render(request, "shop/studio/form.html", {"section": "products",
        "title": "Modifier le produit" if pk else "Ajouter un produit", "form": form,
        "image_formset": image_formset,
        "back_url": "studio:products", "object": obj, "delete_url": "studio:product_delete" if pk else None})

@studio_access("delete_product")
def product_delete(request, pk):
    obj = get_object_or_404(Product, pk=pk)
    if request.method == "POST":
        try:
            obj.delete()
            messages.success(request, "Produit supprimé.")
        except ProtectedError:
            messages.error(request, "Ce produit figure dans une commande. Masquez-le en décochant sa visibilité.")
        return redirect("studio:products")
    return render(request, "shop/studio/confirm.html", {"section": "products", "title": "Supprimer le produit",
        "object": obj, "back_url": "studio:products"})

@studio_access("view_category")
def categories(request):
    form = CategoryGroupImagesForm(request.POST or None, request.FILES or None)
    if request.method == "POST":
        if not request.user.has_perm("shop.change_category"):
            raise PermissionDenied
        if form.is_valid():
            for group in (Category.Group.FEMME, Category.Group.ENFANTS):
                image = form.cleaned_data.get(group.value)
                if image:
                    CategoryGroupImage.objects.update_or_create(group=group.value, defaults={"image_file": image})
            messages.success(request, "Images des rayons enregistrées.")
            return redirect("studio:categories")
    return render(request, "shop/studio/categories.html", {"section": "categories", "title": "Collections",
        "page": page(request, Category.objects.all()), "group_image_form": form,
        "group_images": {image.group: image for image in CategoryGroupImage.objects.all()}})

@studio_access()
def category_form(request, pk=None):
    if not request.user.has_perm("shop.change_category" if pk else "shop.add_category"):
        raise PermissionDenied
    obj = get_object_or_404(Category, pk=pk) if pk else None
    form = CategoryForm(request.POST or None, request.FILES or None, instance=obj)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Collection enregistrée.")
        return redirect("studio:categories")
    return render(request, "shop/studio/form.html", {"section": "categories",
        "title": "Modifier la collection" if pk else "Ajouter une collection", "form": form,
        "back_url": "studio:categories", "object": obj, "delete_url": "studio:category_delete" if pk else None})

@studio_access("delete_category")
def category_delete(request, pk):
    obj = get_object_or_404(Category, pk=pk)
    if request.method == "POST":
        try:
            obj.delete()
            messages.success(request, "Collection supprimée.")
        except ProtectedError:
            messages.error(request, "Déplacez les produits de cette collection avant de la supprimer.")
        return redirect("studio:categories")
    return render(request, "shop/studio/confirm.html", {"section": "categories", "title": "Supprimer la collection",
        "object": obj, "back_url": "studio:categories"})

@studio_access("view_order")
def orders(request):
    qs = Order.objects.order_by("-created_at")
    q = request.GET.get("q", "").strip()
    status = request.GET.get("status", "")
    if q:
        qs = qs.filter(Q(name__icontains=q) | Q(email__icontains=q))
    if status in Order.Status.values:
        qs = qs.filter(status=status)
    return render(request, "shop/studio/orders.html", {"section": "orders", "title": "Commandes",
        "page": page(request, qs), "q": q, "status_filter": status, "statuses": Order.Status.choices})

@studio_access("view_order")
def order_detail(request, pk):
    obj = get_object_or_404(Order, pk=pk)
    if request.method == "POST" and not request.user.has_perm("shop.change_order"):
        raise PermissionDenied
    form = OrderStatusForm(request.POST or None, instance=obj)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Statut mis à jour.")
        return redirect("studio:order_detail", pk=pk)
    return render(request, "shop/studio/order_detail.html", {"section": "orders", "title": f"Commande n° {pk}",
        "object": obj, "form": form, "subtotal": obj.total - obj.delivery_fee,
        "lines": obj.lines.select_related("product")})

@studio_access()
def delivery_settings(request):
    settings = StoreSettings.current()
    if not request.user.has_perm("shop.change_storesettings"):
        raise PermissionDenied
    form = DeliverySettingsForm(request.POST or None, instance=settings)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Frais de livraison mis à jour.")
        return redirect("studio:delivery_settings")
    return render(request, "shop/studio/delivery_settings.html", {
        "section": "delivery", "title": "Livraison", "form": form,
        "delivery_fee": settings.delivery_fee,
    })
