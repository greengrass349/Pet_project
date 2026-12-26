from assets.views import perform_maintenance
from django.contrib import admin
from django.urls import path, include
from assets.views import (
    audit_device,
    dashboard, 
    add_device, 
    write_off_device, 
    edit_device, 
    device_detail, 
    export_devices_csv, 
    print_transfer_act, 
    toggle_delete_device,
    transfer_device,  # Додали передачу
    create_ticket,     # Додали заявки на ремонт
    tickets_list, 
    update_ticket
)

urlpatterns = [
    path('device/<int:device_id>/audit/', audit_device, name='audit_device'),
    path('tickets/', tickets_list, name='tickets_list'),
    path('ticket/<int:ticket_id>/update/', update_ticket, name='update_ticket'),
    # Системні маршрути
    path('admin/', admin.site.urls),
    path('accounts/', include('django.contrib.auth.urls')), 
    path('device/<int:device_id>/maintenance/', perform_maintenance, name='perform_maintenance'),
    # Головна сторінка та експорт
    path('', dashboard, name='dashboard'),
    path('export/', export_devices_csv, name='export_devices_csv'),
    
    # Робота з пристроями (Основний CRUD)
    path('add/', add_device, name='add_device'),
    path('device/<int:device_id>/', device_detail, name='device_detail'),
    path('edit/<int:device_id>/', edit_device, name='edit_device'),
    path('delete/<int:device_id>/', toggle_delete_device, name='toggle_delete_device'),
    path('device/<int:device_id>/act/', print_transfer_act, name='print_transfer_act'),
    
    # === НОВІ МАРШРУТИ ДЛЯ МОДАЛЬНИХ ВІКОН ===
    path('device/<int:device_id>/transfer/', transfer_device, name='transfer_device'),
    path('device/<int:device_id>/write-off/', write_off_device, name='write_off_device'),
    path('device/<int:device_id>/ticket/', create_ticket, name='create_ticket'),
]

# Налаштування заголовків адмін-панелі
admin.site.site_header = "Система обліку ІТ-активів"  # Текст у синій шапці зверху
admin.site.site_title = "IT Asset Manager"            # Текст на вкладці браузера
admin.site.index_title = "Управління базою активів"   # Текст на головній сторінці адмінки