from django.urls import path
from . import views

urlpatterns = [
    path('', views.review_list, name='review_list'),
    path('edit/<int:pk>/', views.review_edit, name='review_edit'),
    path('delete/<int:pk>/', views.review_delete, name='review_delete'),
    path('report/', views.fountain_report, name='fountain_report'), 
]