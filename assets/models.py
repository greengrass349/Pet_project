from django.db import models
from django.contrib.auth.models import User

class Category(models.Model):
    name = models.CharField(max_length=100, verbose_name="Назва категорії")

    class Meta:
        verbose_name = "Категорія"
        verbose_name_plural = "Категорії"

    def __str__(self):
        return self.name


class Department(models.Model):
    name = models.CharField(max_length=150, verbose_name="Назва підрозділу")

    class Meta:
        verbose_name = "Підрозділ"
        verbose_name_plural = "Підрозділи"

    def __str__(self):
        return self.name
    

class Employee(models.Model):
    full_name = models.CharField(max_length=150, verbose_name="ПІБ")
    position = models.CharField(max_length=100, verbose_name="Посада")
    division = models.ForeignKey(Department, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Підрозділ")

    class Meta:
        verbose_name = "Працівник"
        verbose_name_plural = "Працівники"

    def __str__(self):
        return self.full_name


class Device(models.Model):
    STATUS_CHOICES = [
        ('in_stock', 'На складі'),
        ('assigned', 'Видано'),
        ('broken', 'В ремонті'),
        ('written_off', 'Списано'),
    ]

    # ================= 1. ОСНОВНА ІНФОРМАЦІЯ (Ідентифікація) =================
    category = models.ForeignKey(Category, on_delete=models.CASCADE, verbose_name="Категорія")
    name = models.CharField(max_length=150, verbose_name="Модель/Назва")
    sku = models.CharField(max_length=50, null=True, blank=True, verbose_name="Артикул (SKU)")
    serial_number = models.CharField(max_length=100, unique=True, verbose_name="Серійний номер")
    inventory_number = models.CharField(max_length=50, unique=True, verbose_name="Інвентарний номер")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='in_stock', verbose_name="Статус")
    assigned_to = models.ForeignKey(Employee, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Поточний власник", related_name='devices')
    
    # ================= 2. АПАРАТНІ ХАРАКТЕРИСТИКИ (Hardware) =================
    cpu_model = models.CharField(max_length=100, blank=True, null=True, verbose_name="Процесор (CPU)")
    ram_capacity = models.CharField(max_length=50, blank=True, null=True, verbose_name="Об'єм оперативної пам'яті (RAM)")
    storage_type = models.CharField(max_length=50, blank=True, null=True, help_text="HDD, SSD, NVMe", verbose_name="Тип накопичувача")
    storage_capacity = models.CharField(max_length=50, blank=True, null=True, verbose_name="Об'єм накопичувача")
    gpu_model = models.CharField(max_length=100, blank=True, null=True, verbose_name="Відеокарта (GPU)")
    motherboard = models.CharField(max_length=100, blank=True, null=True, verbose_name="Материнська плата")
    screen_size = models.CharField(max_length=50, blank=True, null=True, verbose_name="Діагональ екрану")
    screen_resolution = models.CharField(max_length=50, blank=True, null=True, verbose_name="Роздільна здатність")
    form_factor = models.CharField(max_length=50, blank=True, null=True, help_text="ATX, MicroATX, Laptop, MiniPC", verbose_name="Форм-фактор")
    peripherals = models.TextField(blank=True, null=True, verbose_name="Підключена периферія")

    # ================= 3. ПРОГРАМНЕ ЗАБЕЗПЕЧЕННЯ ТА ЛІЦЕНЗІЇ =================
    os_name = models.CharField(max_length=100, blank=True, null=True, verbose_name="Операційна система")
    os_version = models.CharField(max_length=50, blank=True, null=True, verbose_name="Версія ОС / Білд")
    os_license_key = models.CharField(max_length=255, blank=True, null=True, verbose_name="Ліцензійний ключ ОС")
    antivirus_status = models.BooleanField(default=False, verbose_name="Антивірус встановлено")
    mdm_enrolled = models.BooleanField(default=False, verbose_name="Підключено до MDM")
    office_suite = models.CharField(max_length=100, blank=True, null=True, verbose_name="Офісний пакет")

    # ================= 4. МЕРЕЖЕВА ІНФРАСТРУКТУРА (Network) =================
    mac_address_lan = models.CharField(max_length=50, blank=True, null=True, verbose_name="MAC адреса (LAN)")
    mac_address_wifi = models.CharField(max_length=50, blank=True, null=True, verbose_name="MAC адреса (Wi-Fi)")
    ip_address = models.GenericIPAddressField(blank=True, null=True, verbose_name="Статична IP адреса")
    subnet = models.CharField(max_length=50, blank=True, null=True, verbose_name="Підмережа")
    switch_port = models.CharField(max_length=50, blank=True, null=True, verbose_name="Порт комутатора")
    building = models.CharField(max_length=100, blank=True, null=True, verbose_name="Корпус/Будівля")
    floor = models.CharField(max_length=20, blank=True, null=True, verbose_name="Поверх")
    room_number = models.CharField(max_length=50, blank=True, null=True, verbose_name="Номер кабінету")

    # ================= 5. БУХГАЛТЕРІЯ ТА ФІНАНСИ (1C Logic) =================
    supplier = models.CharField(max_length=150, blank=True, null=True, verbose_name="Постачальник / Контрагент")
    purchase_date = models.DateField(blank=True, null=True, verbose_name="Дата закупівлі")
    invoice_number = models.CharField(max_length=100, blank=True, null=True, verbose_name="Номер накладної")
    initial_cost = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True, verbose_name="Початкова вартість")
    currency = models.CharField(max_length=10, default="UAH", verbose_name="Валюта")
    warranty_months = models.IntegerField(default=12, verbose_name="Гарантія (місяців)")
    warranty_end_date = models.DateField(blank=True, null=True, verbose_name="Кінець гарантії")
    depreciation_group = models.CharField(max_length=100, blank=True, null=True, verbose_name="Група амортизації")
    residual_value = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True, verbose_name="Залишкова вартість")
    write_off_document = models.CharField(max_length=100, blank=True, null=True, verbose_name="Акт списання №")

    # ================= 6. СЕРВІСНЕ ОБСЛУГОВУВАННЯ ТА СТАН =================
    last_maintenance_date = models.DateField(blank=True, null=True, verbose_name="Останнє ТО")
    next_maintenance_date = models.DateField(blank=True, null=True, verbose_name="Наступне заплановане ТО")
    repair_count = models.IntegerField(default=0, verbose_name="Кількість ремонтів")
    physical_condition = models.CharField(max_length=255, blank=True, null=True, help_text="Опис подряпин, сколів тощо", verbose_name="Зовнішній стан")
    notes = models.TextField(blank=True, null=True, verbose_name="Додаткові примітки")

    # ================= 7. СИСТЕМНІ ПОЛЯ =================
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата додавання")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Дата оновлення")
    is_deleted = models.BooleanField(default=False, verbose_name="Помітка на видалення")

    class Meta:
        verbose_name = "Пристрій"
        verbose_name_plural = "Пристрої"

    def __str__(self):
        return f"{self.name} ({self.inventory_number})"


class DeviceLog(models.Model):
    """Регістр історії (як у 1С) для фіксації всіх змін"""
    device = models.ForeignKey(Device, on_delete=models.CASCADE, related_name='logs')
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, verbose_name="Хто змінив")
    action = models.CharField(max_length=255, verbose_name="Що відбулося")
    timestamp = models.DateTimeField(auto_now_add=True, verbose_name="Дата та час")

    class Meta:
        ordering = ['-timestamp'] # Сортуємо так, щоб найновіші записи були зверху
        verbose_name = "Запис історії"
        verbose_name_plural = "Історія переміщень"

    def __str__(self):
        return f"{self.timestamp.strftime('%d.%m.%Y %H:%M')} | {self.device.name} -> {self.action}"
    
class ServiceTicket(models.Model):
    """Модуль заявок на ремонт (HelpDesk)"""
    PRIORITY_CHOICES = [
        ('low', '🟢 Низький (Не терміново)'),
        ('medium', '🟡 Середній (Заважає роботі)'),
        ('high', '🔴 Критичний (Робота зупинена)'),
    ]
    STATUS_CHOICES = [
        ('open', '🆕 Нова'),
        ('in_progress', '⏳ В процесі діагностики'),
        ('waiting_parts', '📦 Очікування запчастин'),
        ('closed', '✅ Вирішено'),
    ]

    device = models.ForeignKey(Device, on_delete=models.CASCADE, related_name='tickets', verbose_name="Пристрій")
    title = models.CharField(max_length=200, verbose_name="Коротка суть проблеми")
    description = models.TextField(verbose_name="Детальний опис поломки")
    
    priority = models.CharField(max_length=20, choices=PRIORITY_CHOICES, default='medium', verbose_name="Пріоритет")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='open', verbose_name="Статус заявки")
    
    reported_by = models.ForeignKey(Employee, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Хто повідомив")
    
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Створено")
    resolved_at = models.DateTimeField(null=True, blank=True, verbose_name="Дата вирішення")
    resolution_notes = models.TextField(blank=True, null=True, verbose_name="Рішення (як полагодили)")

    class Meta:
        verbose_name = "Сервісна заявка"
        verbose_name_plural = "Сервісні заявки (HelpDesk)"
        ordering = ['-created_at']

    def __str__(self):
        return f"Заявка #{self.id} | {self.device.name} - {self.get_status_display()}"