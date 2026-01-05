from django.db import models
from django.contrib.auth.models import User
from products.models import Product


class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, verbose_name='profile')
    phone_number = models.CharField(max_length=15, blank=True, null=True)
    user_address = models.CharField(max_length=255, blank=True, null=True)

    def __str__(self):
        return f"{self.user.name} profile"


class Cart(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, verbose_name='ID_пользователя')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата создания')

    def __str__(self):
        return f"Корзина пользователя - {self.user.name}"


class CartItem(models.Model):
    cart = models.OneToOneField(Cart, on_delete=models.CASCADE, verbose_name='ID_корзины')
    product_id = models.OneToOneField(Product, on_delete=models.CASCADE, verbose_name='ID_товара')
    quantity = models.DecimalField(max_digits=10, default=0, decimal_places=2)
