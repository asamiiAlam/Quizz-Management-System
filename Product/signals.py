from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Product


@receiver(post_save, sender=Product)
def update_related_combos(sender, instance, **kwargs):

    if instance.is_combo:
        return

    combos = instance.combo_products_set.all()

    for combo in combos:
        combo.price = combo.get_combo_price()
        combo.stock_quantity = combo.get_combo_stock_quantity()
        combo.save(update_fields=['price', 'stock_quantity'])