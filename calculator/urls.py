from django.urls import path
from . import views

urlpatterns = [
    # API
    path('api/services/', views.api_services, name='api_services'),

    # Ресурсы проекта
    path('projects/<int:project_pk>/resource/add/', views.resource_add, name='resource_add'),
    path('projects/<int:project_pk>/resource/add/', views.resource_add, name='resource_add'),
    path('resource/<int:pk>/edit/', views.resource_edit, name='resource_edit'),
    path('resource/<int:pk>/delete/', views.resource_delete, name='resource_delete'),

    # Проекты
    path('', views.project_list, name='project_list'),
    path('projects/create/', views.project_create, name='project_create'),
    path('projects/<int:pk>/', views.project_detail, name='project_detail'),
    path('projects/<int:pk>/edit/', views.project_edit, name='project_edit'),
    path('projects/<int:pk>/delete/', views.project_delete, name='project_delete'),

    # Заказчики
    path('customers/', views.customer_list, name='customer_list'),
    path('customers/create/', views.customer_create, name='customer_create'),
    path('customers/<int:pk>/edit/', views.customer_edit, name='customer_edit'),
    path('customers/<int:pk>/delete/', views.customer_delete, name='customer_delete'),

    # Сотрудники
    path('staff/', views.staff_list, name='staff_list'),
    path('staff/create/', views.staff_create, name='staff_create'),
    path('staff/<int:pk>/edit/', views.staff_edit, name='staff_edit'),
    path('staff/<int:pk>/delete/', views.staff_delete, name='staff_delete'),

    # Исполнители
    path('contractors/', views.contractor_list, name='contractor_list'),
    path('contractors/create/', views.contractor_create, name='contractor_create'),
    path('contractors/<int:pk>/edit/', views.contractor_edit, name='contractor_edit'),
    path('contractors/<int:pk>/delete/', views.contractor_delete, name='contractor_delete'),

    # Оборудование
    path('equipment/', views.equipment_list, name='equipment_list'),
    path('equipment/create/', views.equipment_create, name='equipment_create'),
    path('equipment/<int:pk>/edit/', views.equipment_edit, name='equipment_edit'),
    path('equipment/<int:pk>/delete/', views.equipment_delete, name='equipment_delete'),

    # Пользователи
    path('users/', views.user_list, name='user_list'),
    path('users/create/', views.user_create, name='user_create'),
    path('users/<int:pk>/edit/', views.user_edit, name='user_edit'),
    path('users/<int:pk>/delete/', views.user_delete, name='user_delete'),

    # Рабочие области
    path('workspaces/', views.workspace_list, name='workspace_list'),
    path('workspaces/create/', views.workspace_create, name='workspace_create'),
    path('workspaces/<int:pk>/edit/', views.workspace_edit, name='workspace_edit'),
    path('workspaces/<int:pk>/delete/', views.workspace_delete, name='workspace_delete'),

    # Данные компании
    path('company/', views.company_data, name='company_data'),

    # Работа с документами
    path('projects/<int:pk>/kp/<str:format>/', views.project_kp, name='project_kp'),
    path('projects/<int:pk>/nma/<str:format>/', views.project_nma, name='project_nma'),

    #ТЗ
path('projects/<int:pk>/edit-tz/', views.project_edit_technical_task, name='project_edit_technical_task'),
]
