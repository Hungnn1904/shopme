import json
from django.core.cache import cache
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status


def get_cart_key(user_id):
    return f"cart:user:{user_id}"


class CartView(APIView):
    def get(self, request):
        user_id = request.query_params.get('user_id', 'anon')
        cart = cache.get(get_cart_key(user_id), {})
        items = list(cart.values())
        total = sum(i['price'] * i['quantity'] for i in items)
        return Response({'user_id': user_id, 'items': items, 'total': total, 'count': len(items)})


class CartAddView(APIView):
    def post(self, request):
        user_id = request.data.get('user_id', 'anon')
        product_id = request.data.get('product_id')
        service = request.data.get('service', 'unknown')
        qty = int(request.data.get('quantity', 1))
        price = float(request.data.get('price', 0))
        name = request.data.get('name', '')
        emoji = request.data.get('image_emoji', '📦')

        if not product_id:
            return Response({'error': 'product_id required'}, status=400)

        key = get_cart_key(user_id)
        cart = cache.get(key, {})
        item_key = f"{service}_{product_id}"

        if item_key in cart:
            cart[item_key]['quantity'] += qty
        else:
            cart[item_key] = {
                'item_key': item_key,
                'product_id': product_id,
                'service': service,
                'name': name,
                'price': price,
                'quantity': qty,
                'image_emoji': emoji,
            }
        cache.set(key, cart, timeout=86400 * 7)  # 7 days
        return Response({'ok': True, 'cart_count': len(cart)})


class CartItemView(APIView):
    def put(self, request, item_key):
        user_id = request.data.get('user_id', 'anon')
        qty = int(request.data.get('quantity', 1))
        key = get_cart_key(user_id)
        cart = cache.get(key, {})
        if item_key not in cart:
            return Response({'error': 'Item not found'}, status=404)
        if qty <= 0:
            del cart[item_key]
        else:
            cart[item_key]['quantity'] = qty
        cache.set(key, cart, timeout=86400 * 7)
        return Response({'ok': True})

    def delete(self, request, item_key):
        user_id = request.query_params.get('user_id', 'anon')
        key = get_cart_key(user_id)
        cart = cache.get(key, {})
        cart.pop(item_key, None)
        cache.set(key, cart, timeout=86400 * 7)
        return Response({'ok': True})


class CartClearView(APIView):
    def delete(self, request):
        user_id = request.query_params.get('user_id', 'anon')
        cache.delete(get_cart_key(user_id))
        return Response({'ok': True})
