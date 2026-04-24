import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from django.contrib.auth.models import User
from .models import Order, Product
from .cart import Cart


class CartConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.user_id = self.scope['url_route']['kwargs']['user_id']
        self.room_group_name = f'cart_{self.user_id}'

        # Join room group
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )

        await self.accept()

    async def disconnect(self, close_code):
        # Leave room group
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )

    # Receive message from WebSocket
    async def receive(self, text_data):
        text_data_json = json.loads(text_data)
        action = text_data_json['action']

        if action == 'update_cart':
            await self.update_cart(text_data_json)
        elif action == 'get_cart':
            await self.send_cart_data()

    async def update_cart(self, data):
        # Update cart in database/session
        cart_data = data.get('cart_data', {})
        # Broadcast cart update to group
        await self.channel_layer.group_send(
            self.room_group_name,
            {
                'type': 'cart_update',
                'cart_data': cart_data
            }
        )

    async def send_cart_data(self):
        # Send current cart data
        cart = Cart(self.scope)
        cart_data = {
            'items': list(cart),
            'total_price': str(cart.get_total_price()),
            'item_count': len(cart)
        }

        await self.send(text_data=json.dumps({
            'type': 'cart_data',
            'data': cart_data
        }))

    # Receive message from room group
    async def cart_update(self, event):
        cart_data = event['cart_data']

        # Send message to WebSocket
        await self.send(text_data=json.dumps({
            'type': 'cart_update',
            'data': cart_data
        }))


class NotificationConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.user_id = self.scope['url_route']['kwargs']['user_id']
        self.room_group_name = f'notifications_{self.user_id}'

        # Join room group
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )

        await self.accept()

    async def disconnect(self, close_code):
        # Leave room group
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )

    # Receive message from room group
    async def order_update(self, event):
        order_data = event['order_data']

        # Send message to WebSocket
        await self.send(text_data=json.dumps({
            'type': 'order_update',
            'data': order_data
        }))

    async def inventory_update(self, event):
        product_data = event['product_data']

        # Send message to WebSocket
        await self.send(text_data=json.dumps({
            'type': 'inventory_update',
            'data': product_data
        }))