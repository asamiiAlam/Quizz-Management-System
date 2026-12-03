
from django.contrib import admin
from django.urls import include, path

from .views import ProductListCreateView, ProductRetrieveUpdateDestroyView, ComboProductListCreateView, ComboProductRetrieveUpdateDestroyView
urlpatterns = [
    path('products/', ProductListCreateView.as_view(), name='product-list-create'),
    path('products/<int:pk>/', ProductRetrieveUpdateDestroyView.as_view(), name='product-retrieve-update-destroy'),
    path('combo-products/', ComboProductListCreateView.as_view(), name='combo-product-list-create'),
    path('combo-products/<int:pk>/', ComboProductRetrieveUpdateDestroyView.as_view(), name='combo-product-retrieve-update-destroy'),
    
]
