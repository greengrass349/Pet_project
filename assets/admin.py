from django.contrib import admin
from .models import Category, Department, Employee, Device, DeviceLog, ServiceTicket


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name',)

@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ('name',)

@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'position', 'division')
    list_filter = ('division',)
    search_fields = ('full_name', 'position')

@admin.register(Device)
class DeviceAdmin(admin.ModelAdmin):
    list_display = ('name', 'inventory_number', 'status', 'category', 'assigned_to', 'is_deleted')
    list_filter = ('status', 'category', 'is_deleted', 'building')
    search_fields = ('name', 'inventory_number', 'serial_number', 'sku', 'mac_address_lan', 'ip_address')
    
    # Робимо красиве групування полів в адмінці
    fieldsets = (
        ('📌 Основна інформація', {
            'fields': ('category', 'name', 'sku', 'serial_number', 'inventory_number', 'status', 'assigned_to')
        }),
        ('⚙️ Апаратна частина', {
            'fields': ('cpu_model', 'ram_capacity', 'storage_type', 'storage_capacity', 'gpu_model', 'motherboard', 'screen_size', 'screen_resolution', 'form_factor', 'peripherals'),
            'classes': ('collapse',) # Цей блок можна буде згортати/розгортати
        }),
        ('💽 ПЗ та Ліцензії', {
            'fields': ('os_name', 'os_version', 'os_license_key', 'antivirus_status', 'mdm_enrolled', 'office_suite'),
            'classes': ('collapse',)
        }),
        ('🌐 Мережа та Локація', {
            'fields': ('mac_address_lan', 'mac_address_wifi', 'ip_address', 'subnet', 'switch_port', 'building', 'floor', 'room_number'),
            'classes': ('collapse',)
        }),
        ('💰 Бухгалтерія', {
            'fields': ('supplier', 'purchase_date', 'invoice_number', 'initial_cost', 'currency', 'warranty_months', 'warranty_end_date', 'depreciation_group', 'residual_value', 'write_off_document'),
            'classes': ('collapse',)
        }),
        ('🔧 Обслуговування', {
            'fields': ('last_maintenance_date', 'next_maintenance_date', 'repair_count', 'physical_condition', 'notes'),
            'classes': ('collapse',)
        }),
        ('🛑 Системні налаштування', {
            'fields': ('is_deleted',),
            'classes': ('collapse',)
        }),
    )

@admin.register(DeviceLog)
class DeviceLogAdmin(admin.ModelAdmin):
    list_display = ('timestamp', 'device', 'action', 'user')
    list_filter = ('timestamp', 'user')
    search_fields = ('device__name', 'action')
    readonly_fields = ('timestamp',)

@admin.register(ServiceTicket)
class ServiceTicketAdmin(admin.ModelAdmin):
    list_display = ('id', 'device', 'title', 'priority', 'status', 'created_at')
    list_filter = ('status', 'priority', 'created_at')
    search_fields = ('title', 'description', 'device__name', 'device__inventory_number')
    readonly_fields = ('created_at', 'resolved_at')
    list_display_links = ('id', 'title')