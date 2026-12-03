from django.contrib import admin

# Register your models here.
from . models import Product

class ProductAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'price', 'stock_quantity', 'is_combo')
    list_filter = ('is_combo',)
    search_fields = ('name',)
    ordering = ('id',)
admin.site.register(Product, ProductAdmin)