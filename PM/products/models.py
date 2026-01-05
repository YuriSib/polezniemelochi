from django.db import models
from django.contrib.auth.models import User
from django.contrib.postgres.fields import ArrayField


class Product(models.Model):
    sbis_id = models.TextField(max_length=20, verbose_name='СБИС ID', unique=True)
    name = models.TextField(max_length=255, verbose_name='Название товара', null=True, blank=False)
    description = models.TextField(max_length=10000, default=False, verbose_name='Описание', null=True)
    parameters = models.JSONField(default=dict, blank=True, null=True)

    images_response = ArrayField(models.CharField(max_length=1000, blank=True, null=True), null=True)

    category = models.ForeignKey('Category', on_delete=models.CASCADE, verbose_name='Категории', null=True, blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2, null=True)

    stocks_mol = models.DecimalField(max_digits=10, decimal_places=2, null=True)
    stocks_kh = models.DecimalField(max_digits=10, decimal_places=2, null=True)
    stocks_9 = models.DecimalField(max_digits=10, decimal_places=2, null=True)
    stocks_sol = models.DecimalField(max_digits=10, decimal_places=2, null=True)
    general_stocks = models.DecimalField(max_digits=10, decimal_places=2, null=True)

    """Пример добавления нового объекта в модель:

    product = Product.objects.create(sbis_id = "X8944251", name="T-shirt", 'category_id': 1147039) --- создаю новый объект
    product.parameters["material"] = "cotton"                     --- добавляю новый параметр
    product.images = ['path/to/image1.jpg', 'path/to/image2.jpg'] --- добавляю фото
    product.save()                                                --- сохраняю объект"""

    def __str__(self):
        return f'{self.name}: {self.price}'


class Category(models.Model):
    id = models.IntegerField(primary_key=True)
    name = models.TextField(max_length=255)
    parent = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name='children')

    class Meta:
        verbose_name_plural = "Categories"

    def __str__(self):
        return f'{self.name}'


class Review(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, verbose_name='Наименование товара')
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='Имя пользователя')
    rating = models.DecimalField(max_digits=3, default=0, decimal_places=2)
    comment = models.CharField(max_length=1000, default=False, verbose_name='Комментарий')
