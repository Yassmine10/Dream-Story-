from django.db import migrations, models
import django.db.models.deletion
from django.utils.text import slugify

def migrate_categories(apps, schema_editor):
    Product = apps.get_model("shop", "Product")
    Category = apps.get_model("shop", "Category")
    names = ["Abayas", "Robes", "Hijabs", "Filles", "Garçons"]
    for product in Product.objects.all():
        name = product.category or "Autres"
        category, _ = Category.objects.get_or_create(
            slug=slugify(name),
            defaults={"name": name, "group": "enfants" if name in ("Filles", "Garçons") else "femme",
                      "position": names.index(name) if name in names else len(names)}
        )
        product.category_ref_id = category.pk
        product.save(update_fields=["category_ref"])

class Migration(migrations.Migration):
    dependencies = [("shop", "0003_alter_product_category")]
    operations = [
        migrations.CreateModel(
            name="Category",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("name", models.CharField(max_length=80)),
                ("slug", models.SlugField(unique=True)),
                ("group", models.CharField(choices=[("femme", "Femme"), ("enfants", "Enfants")], max_length=20)),
                ("position", models.PositiveIntegerField(default=0)),
            ],
            options={"ordering": ("position", "name"), "verbose_name_plural": "Catégories"},
        ),
        migrations.AddField(model_name="product", name="category_ref",
            field=models.ForeignKey(null=True, on_delete=django.db.models.deletion.PROTECT, related_name="products", to="shop.category")),
        migrations.AddField(model_name="product", name="image_file",
            field=models.ImageField(blank=True, upload_to="products/")),
        migrations.AlterField(model_name="product", name="image",
            field=models.CharField(blank=True, help_text="Chemin d’image existant, facultatif.", max_length=200)),
        migrations.RunPython(migrate_categories, migrations.RunPython.noop),
        migrations.RemoveField(model_name="product", name="category"),
        migrations.RenameField(model_name="product", old_name="category_ref", new_name="category"),
        migrations.AlterField(model_name="product", name="category",
            field=models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="products", to="shop.category")),
    ]
