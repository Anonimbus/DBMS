from django.urls import path
from . import views

# namespace - lets you do {% url 'inventory:dashboard' %} in templates
app_name = 'inventory'  

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('items/', views.item_list, name='item_list'),
    path('items/<int:pk>/', views.item_detail, name='item_detail'),
    path('members/', views.member_list, name='member_list'),
    path('issues/', views.issue_list, name='issue_list'),
    path('returns/', views.return_list, name='return_list'),
]