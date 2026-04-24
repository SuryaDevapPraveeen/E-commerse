from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync
from .models import Order, OrderItem, Product


@receiver(post_save, sender=Order)
def order_created_notification(sender, instance, created, **kwargs):
    if created:
        channel_layer = get_channel_layer()
        if instance.user:
            async_to_sync(channel_layer.group_send)(
                f'notifications_{instance.user.id}',
                {
                    'type': 'order_update',
                    'order_data': {
                        'id': instance.id,
                        'status': 'created',
                        'total': str(instance.get_total_cost()),
                        'created': instance.created.isoformat()
                    }
                }
            )


@receiver(post_save, sender=OrderItem)
def update_inventory_on_order(sender, instance, created, **kwargs):
    if created:
        # Reduce stock when order item is created
        product = instance.product
        if product.stock >= instance.quantity:
            product.stock -= instance.quantity
            product.save()

            # Send real-time inventory update
            channel_layer = get_channel_layer()
            async_to_sync(channel_layer.group_send)(
                'inventory_updates',
                {
                    'type': 'inventory_update',
                    'product_data': {
                        'id': product.id,
                        'name': product.name,
                        'stock': product.stock,
                        'available': product.available and product.is_in_stock()
                    }
                }
            )


@receiver(post_delete, sender=OrderItem)
def restore_inventory_on_order_cancel(sender, instance, **kwargs):
    # Restore stock when order item is deleted (order cancelled)
    product = instance.product
    product.stock += instance.quantity
    product.save()

    # Send real-time inventory update
    channel_layer = get_channel_layer()
    async_to_sync(channel_layer.group_send)(
        'inventory_updates',
        {
            'type': 'inventory_update',
            'product_data': {
                'id': product.id,
                'name': product.name,
                'stock': product.stock,
                'available': product.available and product.is_in_stock()
            }
        }
    )