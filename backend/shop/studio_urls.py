from django.urls import path
from . import studio

app_name = "studio"
urlpatterns = [
    path("login/", studio.StudioLoginView.as_view(), name="login"),
    path("", studio.dashboard, name="dashboard"),
    path("studio/products/", studio.products, name="products"),
    path("studio/products/add/", studio.product_form, name="product_add"),
    path("studio/products/<int:pk>/view/", studio.product_detail, name="product_detail"),
    path("studio/products/<int:pk>/", studio.product_form, name="product_edit"),
    path("studio/products/<int:pk>/delete/", studio.product_delete, name="product_delete"),
    path("studio/collections/", studio.categories, name="categories"),
    path("studio/collections/add/", studio.category_form, name="category_add"),
    path("studio/collections/<int:pk>/", studio.category_form, name="category_edit"),
    path("studio/collections/<int:pk>/delete/", studio.category_delete, name="category_delete"),
    path("studio/orders/", studio.orders, name="orders"),
    path("studio/orders/<int:pk>/", studio.order_detail, name="order_detail"),
    path("studio/delivery/", studio.delivery_settings, name="delivery_settings"),
]
