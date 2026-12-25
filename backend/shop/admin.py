from django.contrib import admin
from .models import Category, Product, Order, OrderLine, StoreSettings

@admin.register(StoreSettings)
class StoreSettingsAdmin(admin.ModelAdmin):
    list_display = ("delivery_fee",)

    def has_add_permission(self, request):
        return not StoreSettings.objects.exists() and super().has_add_permission(request)

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "group", "position")
    prepopulated_fields = {"slug": ("name",)}
    list_editable = ("position",)

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "price", "active")
    list_filter = ("category", "active")

class OrderLineInline(admin.TabularInline):
    model = OrderLine
    extra = 0
    readonly_fields = ("product", "quantity", "unit_price", "chosen_color", "chosen_size")

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "phone", "email", "status", "delivery_fee", "total", "created_at")
    list_filter = ("status", "created_at")
    search_fields = ("name", "email", "id")
    list_editable = ("status",)
    ordering = ("-created_at",)
    readonly_fields = ("name", "phone", "email", "address", "delivery_fee", "total", "created_at")
    inlines = [OrderLineInline]

    def has_add_permission(self, request):
        return False

admin.site.index_template = "shop/admin_index.html"
admin.site.site_header = "Administration Dream Story"
admin.site.site_title = "Dream Story"
admin.site.index_title = "Tableau de bord"
