from django.db import models

# Create your models here.
class Product(models.Model):
    status_choices = (
        ('Active', 'Active'),
        ('Inactive', 'Inactive'),
    )
    name = models.CharField(max_length=100)
    description = models.TextField()
    price = models.DecimalField(max_digits=10, decimal_places=2,default=0.00)
    stock_quantity = models.PositiveIntegerField(default=0)
    status = models.CharField(max_length=10, choices=status_choices, default='Active')
    sku= models.CharField(max_length=50, unique=True)
    image= models.ImageField(upload_to='product_images/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)                  
    #if the product is a combooo
    is_combo= models.BooleanField(default=False)
    combo_products= models.ManyToManyField('self', blank=True,related_name='combo_products_set', symmetrical=False)
    discount_percentage= models.DecimalField(max_digits=5, decimal_places=2, default=0.00)
          
    def get_combo_price(self):
        return sum([p.price for p in self.combo_products.all()]) * (1 - self.discount_percentage / 100)

    def get_combo_stock_quantity(self):
        return min([p.stock_quantity for p in self.combo_products.all()])
    def __str__(self):
        return self.name