from django.db import migrations, models

class Migration(migrations.Migration):
    dependencies = [("shop", "0006_convert_eur_amounts_to_tnd")]
    operations = [
        migrations.AddField(
            model_name="category",
            name="image_file",
            field=models.ImageField(blank=True, upload_to="collections/"),
        ),
    ]
