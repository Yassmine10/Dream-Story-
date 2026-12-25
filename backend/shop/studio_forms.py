from django import forms
from django.utils.text import slugify
import re
from .models import Category, Product, Order, ProductImage, StoreSettings

class ProductForm(forms.ModelForm):
    available_colors = forms.CharField(
        required=False, label="Couleurs disponibles",
        help_text="Séparez les couleurs par des virgules. Ajoutez un code couleur facultatif avec |, par exemple Noir|#171717, Beige|#c8aa91.",
        widget=forms.TextInput(attrs={"placeholder": "Rose poudré, Bordeaux, Noir"})
    )
    available_sizes = forms.CharField(
        required=False, label="Tailles disponibles",
        help_text="Séparez les tailles par des virgules, par exemple S, M, L, XL.",
        widget=forms.TextInput(attrs={"placeholder": "S, M, L, XL"})
    )
    unavailable_sizes = forms.CharField(
        required=False, label="Tailles indisponibles",
        help_text="Ces tailles seront grisées et marquées comme indisponibles, par exemple 42, 44, 46.",
        widget=forms.TextInput(attrs={"placeholder": "42, 44, 46"})
    )

    class Meta:
        model = Product
        fields = ("name", "category", "color", "price", "image_file", "description", "active")
        labels = {"name": "Nom du produit", "category": "Catégorie", "color": "Couleur principale",
                  "price": "Prix (TND)", "image_file": "Photo", "description": "Description", "active": "Visible en boutique"}
        widgets = {"description": forms.Textarea(attrs={"rows": 4}), "price": forms.NumberInput(attrs={"step": "0.001", "min": "0"})}

    def clean_price(self):
        price = self.cleaned_data["price"]
        if price < 0:
            raise forms.ValidationError("Le prix doit être positif.")
        return price

    @staticmethod
    def parse_options(value, limit):
        values = []
        for item in value.split(","):
            item = item.strip()
            if item and item not in values:
                values.append(item)
        if len(values) > limit:
            raise forms.ValidationError(f"Ajoutez au maximum {limit} choix.")
        return values

    def clean_available_colors(self):
        return self.parse_options(self.cleaned_data["available_colors"], 30)

    def clean_available_sizes(self):
        return self.parse_options(self.cleaned_data["available_sizes"], 20)

    def clean_unavailable_sizes(self):
        return self.parse_options(self.cleaned_data["unavailable_sizes"], 20)

    def clean(self):
        data = super().clean()
        available = set(data.get("available_sizes", []))
        unavailable = set(data.get("unavailable_sizes", []))
        if available & unavailable:
            self.add_error("unavailable_sizes", "Une taille ne peut pas être disponible et indisponible à la fois.")
        for raw in data.get("available_colors", []):
            if "|" not in raw:
                continue
            parts = raw.split("|", 1)
            if not parts[0].strip() or not re.fullmatch(r"#[0-9a-fA-F]{6}", parts[1].strip()):
                self.add_error("available_colors", "Format couleur attendu : Nom|#RRGGBB.")
                break
        return data

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk:
            self.fields["available_colors"].initial = ", ".join(
                self.instance.available_colors or ([self.instance.color] if self.instance.color else [])
            )
            self.fields["available_sizes"].initial = ", ".join(self.instance.available_sizes or [])
            self.fields["unavailable_sizes"].initial = ", ".join(self.instance.unavailable_sizes or [])

    def save(self, commit=True):
        product = super().save(commit=False)
        product.available_colors = self.cleaned_data.get("available_colors", [])
        product.available_sizes = self.cleaned_data.get("available_sizes", [])
        product.unavailable_sizes = self.cleaned_data.get("unavailable_sizes", [])
        if not product.available_colors and product.color:
            product.available_colors = [product.color]
        if commit:
            product.save()
            self.save_m2m()
        return product

class ProductImageForm(forms.ModelForm):
    class Meta:
        model = ProductImage
        fields = ("color", "image_file", "position")
        labels = {"color": "Couleur associée", "image_file": "Image", "position": "Ordre"}
        widgets = {"color": forms.TextInput(attrs={"placeholder": "Ex. Noir, Bordeaux…"}),
                   "position": forms.NumberInput(attrs={"min": "0"})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["color"].help_text = "Nom exact d’une couleur du produit. Laissez vide pour une image commune."
        self.fields["image_file"].required = not bool(self.instance and self.instance.pk)

class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ("name", "slug", "group", "image_file", "position")
        labels = {"name": "Nom de la catégorie", "slug": "Identifiant URL", "group": "Rayon",
                  "image_file": "Photo de la collection", "position": "Ordre d’affichage"}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["slug"].required = False
        self.fields["slug"].help_text = "Facultatif, généré à partir du nom."

    def clean(self):
        data = super().clean()
        if not data.get("slug") and data.get("name"):
            data["slug"] = slugify(data["name"])
            if not data["slug"]:
                self.add_error("slug", "Renseignez un identifiant URL.")
            elif Category.objects.filter(slug=data["slug"]).exclude(pk=self.instance.pk).exists():
                self.add_error("slug", "Cet identifiant existe déjà.")
        return data

class CategoryGroupImagesForm(forms.Form):
    femme = forms.ImageField(required=False, label="Image du rayon Femme")
    enfants = forms.ImageField(required=False, label="Image du rayon Enfants")

class OrderStatusForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ("status",)
        labels = {"status": "Statut de la commande"}

class DeliverySettingsForm(forms.ModelForm):
    class Meta:
        model = StoreSettings
        fields = ("delivery_fee",)
        labels = {"delivery_fee": "Frais de livraison (TND)"}
        widgets = {"delivery_fee": forms.NumberInput(attrs={"step": "0.001", "min": "0"})}

    def clean_delivery_fee(self):
        value = self.cleaned_data["delivery_fee"]
        if value < 0:
            raise forms.ValidationError("Les frais de livraison ne peuvent pas être négatifs.")
        return value
