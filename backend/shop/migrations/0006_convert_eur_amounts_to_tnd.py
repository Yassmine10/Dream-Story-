from decimal import Decimal, ROUND_HALF_UP
from django.db import migrations, models

RATE = Decimal("3.3135")
MILLIEM = Decimal("0.001")

def convert_existing_amounts(apps, schema_editor):
    Product = apps.get_model("shop", "Product")
    Order = apps.get_model("shop", "Order")
    OrderLine = apps.get_model("shop", "OrderLine")

    def convert(value):
        return (value * RATE).quantize(MILLIEM, rounding=ROUND_HALF_UP)

    for model, field in ((Product, "price"), (Order, "total"), (OrderLine, "unit_price")):
        for obj in model.objects.all().iterator():
            setattr(obj, field, convert(getattr(obj, field)))
            obj.save(update_fields=[field])

class Migration(migrations.Migration):
    dependencies = [("shop", "0005_alter_order_total_alter_orderline_unit_price_and_more")]
    operations = [
        migrations.RunPython(convert_existing_amounts, migrations.RunPython.noop),
        migrations.AlterField(model_name="order", name="total",
            field=models.DecimalField(decimal_places=3, max_digits=12)),
        migrations.AlterField(model_name="orderline", name="unit_price",
            field=models.DecimalField(decimal_places=3, max_digits=9)),
        migrations.AlterField(model_name="product", name="price",
            field=models.DecimalField(decimal_places=3, max_digits=9)),
    ]
