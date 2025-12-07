from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='money_dashboard'),
    path('assets/', views.asset_list, name='asset_list'),
    path('assets/create/', views.asset_create, name='asset_create'),
    path('assets/<int:pk>/update/', views.asset_update, name='asset_update'),
    path('assets/<int:pk>/delete/', views.asset_delete, name='asset_delete'),
    path('liabilities/', views.liability_list, name='liability_list'),
    path('liabilities/create/', views.liability_create, name='liability_create'),
    path('liabilities/<int:pk>/update/', views.liability_update, name='liability_update'),
    path('liabilities/<int:pk>/delete/', views.liability_delete, name='liability_delete'),
    path('transactions/', views.transaction_list, name='transaction_list'),
    path('transactions/create/', views.transaction_create, name='transaction_create'),
    path('transactions/<int:pk>/update/', views.transaction_update, name='transaction_update'),
    path('transactions/<int:pk>/delete/', views.transaction_delete, name='transaction_delete'),
    path('report/', views.report, name='report'),
    path('report/csv/<str:start>/<str:end>/', views.report_csv, name='report_csv'),
    path('monthly/', views.monthly_reports, name='monthly_reports'),
]