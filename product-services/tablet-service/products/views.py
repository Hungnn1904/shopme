from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.db.models import Q
from .models import Product
from .serializers import ProductSerializer


class ProductListView(APIView):
    def get(self, request):
        qs = Product.objects.filter(is_active=True)
        q = request.query_params.get('q')
        if q:
            qs = qs.filter(Q(name__icontains=q) | Q(description__icontains=q))
        brand = request.query_params.get('brand')
        if brand:
            qs = qs.filter(brand__icontains=brand)
        min_price = request.query_params.get('min_price')
        max_price = request.query_params.get('max_price')
        if min_price:
            qs = qs.filter(price__gte=float(min_price))
        if max_price:
            qs = qs.filter(price__lte=float(max_price))
        return Response(ProductSerializer(qs, many=True).data)

    def post(self, request):
        serializer = ProductSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=201)
        return Response(serializer.errors, status=400)


class ProductDetailView(APIView):
    def get_object(self, pk):
        try:
            return Product.objects.get(pk=pk)
        except Product.DoesNotExist:
            return None

    def get(self, request, pk):
        obj = self.get_object(pk)
        if not obj:
            return Response({'error': 'Not found'}, status=404)
        return Response(ProductSerializer(obj).data)

    def put(self, request, pk):
        obj = self.get_object(pk)
        if not obj:
            return Response({'error': 'Not found'}, status=404)
        serializer = ProductSerializer(obj, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=400)

    def delete(self, request, pk):
        obj = self.get_object(pk)
        if not obj:
            return Response({'error': 'Not found'}, status=404)
        obj.delete()
        return Response(status=204)


class FeaturedProductsView(APIView):
    def get(self, request):
        qs = Product.objects.filter(is_active=True, badge__in=['Hot', 'New', 'Sale']).order_by('-rating')[:8]
        return Response(ProductSerializer(qs, many=True).data)


class CheckStockView(APIView):
    """Called by order-service to verify availability."""
    def post(self, request):
        product_id = request.data.get('product_id')
        qty = request.data.get('quantity', 1)
        try:
            product = Product.objects.get(pk=product_id, is_active=True)
            if product.stock >= qty:
                product.stock -= qty
                product.save()
                return Response({'available': True, 'name': product.name, 'price': product.price})
            return Response({'available': False, 'stock': product.stock}, status=400)
        except Product.DoesNotExist:
            return Response({'available': False, 'error': 'Not found'}, status=404)
