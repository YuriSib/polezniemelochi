from django.db import models
from users.models import UserProfile
from products.models import Product


class Order(models.Model):
    user = models.ForeignKey(UserProfile, on_delete=models.CASCADE, verbose_name='ID_пользователя')
    status = models.IntegerField(default=0)#например: {"в обработке": 0, "доставлен": 1, "отменен": 2}
    total_price = models.DecimalField(max_digits=10, default=0, decimal_places=2, verbose_name='Общая стоимость заказа')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата создания заказа')
    updated_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата обновления заказа')
    address = models.ForeignKey("Address", on_delete=models.CASCADE, verbose_name='ID_пользователя')

    def __str__(self):
        return f'{self.user}-{self.status}-{self.address}'


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, verbose_name='ID_заказа')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, verbose_name='ID_товара')
    quantity = models.DecimalField(max_digits=10, default=0, decimal_places=2)


class Address(models.Model):
    user = models.ForeignKey(UserProfile, on_delete=models.CASCADE, verbose_name='ID_пользователя')
    district = models.CharField(max_length=100, verbose_name='Улица/Микрорайон')
    home_num = models.IntegerField(verbose_name='№ дома')
    flat_num = models.IntegerField(verbose_name='№ квартиры')

    def __str__(self):
        return f'{self.user}-{self.district}-{self.home_num}-{self.flat_num}'
