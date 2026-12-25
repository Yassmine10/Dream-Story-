from django.db import models

class Category(models.Model):
    class Group(models.TextChoices):
        FEMME = "femme", "Femme"
        ENFANTS = "enfants", "Enfants"

    name = models.CharField(max_length=80)
    slug = models.SlugField(unique=True)
    group = models.CharField(max_length=20, choices=Group.choices)
    position = models.PositiveIntegerField(default=0)
    image_file = models.ImageField(upload_to="collections/", blank=True)

    class Meta:
        ordering = ("position", "name")
        verbose_name_plural = "Catégories"

    def __str__(self):
        return self.name

class CategoryGroupImage(models.Model):
    group = models.CharField(max_length=20, choices=Category.Group.choices, unique=True)
    image_file = models.ImageField(upload_to="collection-groups/")

    class Meta:
        verbose_name = "Image de rayon"
        verbose_name_plural = "Images des rayons"

    def __str__(self):
        return f"Image du rayon {self.get_group_display()}"

class StoreSettings(models.Model):
    delivery_fee = models.DecimalField(max_digits=9, decimal_places=3, default=0)

    class Meta:
        verbose_name = "Paramètre boutique"
        verbose_name_plural = "Paramètres boutique"

    def __str__(self):
        return "Paramètres de livraison"

    @classmethod
    def current(cls):
        settings, _ = cls.objects.get_or_create(pk=1)
        return settings

class Product(models.Model):
    name = models.CharField(max_length=120)
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name="products")
    color = models.CharField(max_length=80)
    available_colors = models.JSONField(default=list, blank=True)
    available_sizes = models.JSONField(default=list, blank=True)
    unavailable_sizes = models.JSONField(default=list, blank=True)
    price = models.DecimalField(max_digits=9, decimal_places=3)
    image = models.CharField(max_length=200, blank=True, help_text="Chemin d’image existant, facultatif.")
    image_file = models.ImageField(upload_to="products/", blank=True)
    description = models.TextField(blank=True)
    active = models.BooleanField(default=True)

    def __str__(self):
        return self.name

class ProductImage(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="images")
    color = models.CharField(max_length=80, blank=True, help_text="Laissez vide pour une image commune.")
    image_file = models.ImageField(upload_to="products/gallery/")
    position = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ("position", "id")
        verbose_name = "Image produit"
        verbose_name_plural = "Images produit"

    def __str__(self):
        return f"{self.product.name} — {self.color or 'commune'}"

class Order(models.Model):
    class Status(models.TextChoices):
        NEW = "new", "Nouvelle"
        PROCESSING = "processing", "En préparation"
        SHIPPED = "shipped", "Expédiée"
        CANCELLED = "cancelled", "Annulée"

    name = models.CharField(max_length=120)
    email = models.EmailField()
    phone = models.CharField(max_length=30, default="")
    address = models.TextField()
    total = models.DecimalField(max_digits=12, decimal_places=3)
    delivery_fee = models.DecimalField(max_digits=9, decimal_places=3, default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.NEW, db_index=True)

    def __str__(self):
        return f"Commande {self.pk}"

class OrderLine(models.Model):
    order = models.ForeignKey(Order, related_name="lines", on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    quantity = models.PositiveIntegerField()
    unit_price = models.DecimalField(max_digits=9, decimal_places=3)
    chosen_color = models.CharField(max_length=80, blank=True)
    chosen_size = models.CharField(max_length=40, blank=True)
