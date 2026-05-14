from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('airports/', views.airport_list, name='airport_list'),
    path('airports/create/', views.airport_create, name='airport_create'),
    path('airports/<int:pk>/edit/', views.airport_edit, name='airport_edit'),
    path('airports/<int:pk>/delete/', views.airport_delete, name='airport_delete'),
    path('routes/', views.route_list, name='route_list'),
    path('routes/create/', views.route_create, name='route_create'),
    path('reports/destination/', views.report_destination, name='report_destination'),
    path('reports/nearest/', views.report_nearest, name='report_nearest'),
    path('reports/statistics/', views.report_statistics, name='report_statistics'),
    path('staff/', views.staff_list, name='staff_list'),
    path('staff/create/', views.staff_create, name='staff_create'),
    path('staff/<int:pk>/edit/', views.staff_edit, name='staff_edit'),
    path('staff/<int:pk>/delete/', views.staff_delete, name='staff_delete'),
    path('routes/<int:pk>/', views.route_detail, name='route_detail'),
]