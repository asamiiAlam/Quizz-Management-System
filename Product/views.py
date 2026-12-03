from django.shortcuts import render

# Create your views here.
from rest_framework.generics import ListCreateAPIView, RetrieveUpdateDestroyAPIView
from .models import Product

from .serializers import ComboProductSerializer, ProductSerializer
class ProductListCreateView(ListCreateAPIView):
    queryset = Product.objects.filter(is_combo=False)
    serializer_class = ProductSerializer


class ProductRetrieveUpdateDestroyView(RetrieveUpdateDestroyAPIView):
    queryset = Product.objects.filter(is_combo=False)
    serializer_class = ProductSerializer


class ComboProductListCreateView(ListCreateAPIView):
    queryset = Product.objects.filter(is_combo=True)
    serializer_class =ComboProductSerializer


class ComboProductRetrieveUpdateDestroyView(RetrieveUpdateDestroyAPIView):
    queryset = Product.objects.filter(is_combo=True)
    serializer_class = ComboProductSerializer

