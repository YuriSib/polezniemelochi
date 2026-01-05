from django.urls import path
from .views import ProductsList, ProductDetail, CategoryDetailView, MainCategoryListView


app_name = 'products'

urlpatterns = [
   path('', MainCategoryListView.as_view()),
   path('<int:pk>', ProductDetail.as_view(), name='product_detail'),
   path('categories/', MainCategoryListView.as_view(), name='main_category'),
   path('categories/<int:parent_id>', CategoryDetailView.as_view(), name='category_detail'),
   path('products/<int:category_id>', ProductsList.as_view(), name='product_list')
]
