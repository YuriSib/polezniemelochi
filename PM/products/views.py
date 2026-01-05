from django.views.generic import ListView, DetailView, TemplateView
from .models import Product, Category
from django.shortcuts import render


class ProductsList(ListView):
    model = Product

    ordering = 'category_id'
    template_name = 'products/products.html'
    context_object_name = 'products'


class ProductDetail(DetailView):
    model = Product
    template_name = 'products/product.html'
    context_object_name = 'product'
    #
    # def get_context_data(self, **kwargs):
    #     context = super().get_context_data(**kwargs)
    #     print(f"model - {context}")


class MainCategoryListView(ListView):
    model = Category

    ordering = 'name'
    template_name = 'products/main_category.html'
    context_object_name = 'categories'
    paginate_by = 30

    def get_queryset(self):
        return Category.objects.filter(parent_id=None)


class CategoryDetailView(TemplateView):
    model = Category

    ordering = 'name'
    template_name = 'products/category_detail.html'
    paginate_by = 30

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        parent_id = self.kwargs.get('parent_id')

        # Получаем категорию
        category = Category.objects.get(id=parent_id)
        context['category'] = category

        # Проверяем, есть ли дочерние категории
        subcategories = Category.objects.filter(parent_id=parent_id)
        if subcategories.exists():
            context['subcategories'] = subcategories
        else:
            # Если нет дочерних категорий, получаем список товаров
            products = Product.objects.filter(category=category)
            context['products'] = products

        return context
