from itertools import count

from rest_framework import serializers
from . models import (
    Product
)
from django.db import transaction


class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = [
            'id','name', 'description', 'sku',
            'price', 'stock_quantity', 'image', 'status'
        ]

        extra_kwargs = {
            'price': {'required': True},
            'stock_quantity': {'required': True},
        }


class ComboProductSerializer(serializers.ModelSerializer):
    
    class Meta:
        model = Product
        fields = [
            'id',
            'name', 'description', 'sku',
            'combo_products', 'discount_percentage',
            'price', 'stock_quantity', 'is_combo',
            'status', 'image'
        ]

        read_only_fields = [
            'price', 'stock_quantity', 'is_combo'
        ]

    @transaction.atomic
    def create (self, validated_data):
        combo_products = validated_data.pop('combo_products', [])

        if not combo_products:
            raise serializers.ValidationError(
                "Combo products cannot be empty."
            )
      
        product = Product.objects.create(
            is_combo=True,
            **validated_data
        )

        product.combo_products.set(combo_products)

        product.price = product.get_combo_price()
        product.stock_quantity = product.get_combo_stock_quantity()
        total_combo_products=len(combo_products)
        if total_combo_products < 2:
            raise serializers.ValidationError(
                "A combo product must contain at least two products."
            )
        if product.stock_quantity <= 0:
            raise serializers.ValidationError(
                "One or more products in the combo are out of stock."
            )
        
        product.save()
        

        return product
    @transaction.atomic
    def update(self, instance, validated_data):

        instance = super().update(instance, validated_data)

        instance.price = instance.get_combo_price()

        instance.stock_quantity = instance.get_combo_stock_quantity()

        instance.save()

        return instance


