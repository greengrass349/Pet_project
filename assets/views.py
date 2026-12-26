import csv
from django.http import HttpResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Q
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Device, Category, Department, Employee, DeviceLog, ServiceTicket
from .forms import DeviceForm
from django.utils import timezone

@login_required
def dashboard(request):
    """Головна сторінка з таблицею, статистикою та пошуком"""
    # 1. Беремо ТІЛЬКИ НЕ ВИДАЛЕНІ пристрої
    all_devices = Device.objects.filter(is_deleted=False)
    
    total_devices = all_devices.count()
    in_stock_count = all_devices.filter(status='in_stock').count()
    assigned_count = all_devices.filter(status='assigned').count()
    broken_count = all_devices.filter(status='broken').count()
    
    devices = all_devices

    search_query = request.GET.get('search', '')
    status_filter = request.GET.get('status', '')

    if status_filter:
        devices = devices.filter(status=status_filter)

    if search_query:
        devices = devices.filter(
            Q(name__icontains=search_query) |
            Q(inventory_number__icontains=search_query) |
            Q(assigned_to__full_name__icontains=search_query)
        )
    
    context = {
        'devices': devices,
        'total_devices': total_devices,
        'in_stock_count': in_stock_count,
        'assigned_count': assigned_count,
        'broken_count': broken_count,
        'search_query': search_query,
        'status_filter': status_filter,
    }
    
    return render(request, 'assets/dashboard.html', context)


@login_required
def add_device(request):
    if request.method == 'POST':
        form = DeviceForm(request.POST)
        if form.is_valid():
            device = form.save()
            DeviceLog.objects.create(
                device=device,
                user=request.user,
                action="Пристрій додано в систему"
            )
            messages.success(request, "Новий пристрій успішно додано!")
            return redirect('dashboard')
    else:
        form = DeviceForm()
    return render(request, 'assets/add_device.html', {'form': form})


@login_required
def edit_device(request, device_id):
    device = get_object_or_404(Device, id=device_id)
    if request.method == 'POST':
        form = DeviceForm(request.POST, instance=device)
        if form.is_valid():
            form.save()
            DeviceLog.objects.create(
                device=device,
                user=request.user,
                action="Оновлено дані або змінено статус вручну"
            )
            messages.success(request, "Параметри пристрою оновлено!")
            return redirect('dashboard')
    else:
        form = DeviceForm(instance=device)
    return render(request, 'assets/edit_device.html', {'form': form, 'device': device})


@login_required
def device_detail(request, device_id):
    device = get_object_or_404(Device, id=device_id)
    employees = Employee.objects.all() # Додаємо список всіх працівників для вікна передачі
    context = {
        'device': device,
        'employees': employees
    }
    return render(request, 'assets/device_detail.html', context)


@login_required
def transfer_device(request, device_id):
    """Обробка вікна передачі техніки"""
    if request.method == 'POST':
        device = get_object_or_404(Device, id=device_id)
        new_emp_id = request.POST.get('new_employee_id')
        comment = request.POST.get('comment', '')
        
        new_emp = get_object_or_404(Employee, id=new_emp_id)
        old_emp_name = device.assigned_to.full_name if device.assigned_to else "Складу"
        
        # Змінюємо власника
        device.assigned_to = new_emp
        device.status = 'assigned'
        device.save()
        
        # Робимо запис в історію
        action_text = f"Передано від {old_emp_name} до {new_emp.full_name}. {comment}"
        DeviceLog.objects.create(device=device, user=request.user, action=action_text)
        
        messages.success(request, f"Пристрій успішно передано працівнику {new_emp.full_name}")
        return redirect('device_detail', device_id=device.id)


@login_required
def write_off_device(request, device_id):
    """Обробка вікна списання"""
    if request.method == 'POST':
        device = get_object_or_404(Device, id=device_id)
        write_off_doc = request.POST.get('write_off_doc')
        reason = request.POST.get('reason')
        
        # Відкріпляємо від працівника і міняємо статус
        old_emp_name = device.assigned_to.full_name if device.assigned_to else "Складу"
        device.assigned_to = None
        device.status = 'written_off'
        device.write_off_document = write_off_doc
        device.save()
        
        # Пишемо в історію
        action_text = f"СПИСАНО (відкріплено від {old_emp_name}). Акт: {write_off_doc}. Причина: {reason}"
        DeviceLog.objects.create(device=device, user=request.user, action=action_text)
        
        messages.warning(request, f"Пристрій переведено в статус 'Списано' згідно з актом {write_off_doc}")
        return redirect('device_detail', device_id=device.id)


@login_required
def create_ticket(request, device_id):
    """Обробка вікна створення заявки на ремонт"""
    if request.method == 'POST':
        device = get_object_or_404(Device, id=device_id)
        title = request.POST.get('title')
        priority = request.POST.get('priority')
        description = request.POST.get('description')
        
        # Створюємо заявку в базі
        ServiceTicket.objects.create(
            device=device,
            title=title,
            priority=priority,
            description=description,
            status='open'
        )
        
        # Автоматично міняємо статус пристрою на "В ремонті"
        device.status = 'broken'
        device.save()
        
        # Записуємо подію в історію
        action_text = f"Створено заявку на ремонт: {title} (Пріоритет: {priority})"
        DeviceLog.objects.create(device=device, user=request.user, action=action_text)
        
        messages.error(request, "Заявку відправлено! Статус пристрою змінено на 'В ремонті'.")
        return redirect('device_detail', device_id=device.id)


@login_required
def export_devices_csv(request):
    response = HttpResponse(content_type='text/csv')
    response.charset = 'utf-8-sig'
    response['Content-Disposition'] = 'attachment; filename="IT_assets_report.csv"'

    writer = csv.writer(response, delimiter=';')
    writer.writerow(['Інвентарний №', 'Модель', 'Категорія', 'Статус', 'Працівник'])

    devices = Device.objects.filter(is_deleted=False)
    search_query = request.GET.get('search', '')
    status_filter = request.GET.get('status', '')

    if status_filter:
        devices = devices.filter(status=status_filter)
        
    if search_query:
        devices = devices.filter(
            Q(name__icontains=search_query) |
            Q(inventory_number__icontains=search_query) |
            Q(assigned_to__full_name__icontains=search_query)
        )

    status_dict = {
        'in_stock': 'На складі',
        'assigned': 'Видано',
        'broken': 'В ремонті',
        'written_off': 'Списано'
    }

    for device in devices:
        employee_str = str(device.assigned_to) if device.assigned_to else '-'
        writer.writerow([
            device.inventory_number,
            device.name,
            device.category.name,
            status_dict.get(device.status, device.status),
            employee_str
        ])

    return response


@login_required
def print_transfer_act(request, device_id):
    device = get_object_or_404(Device, id=device_id)
    return render(request, 'assets/transfer_act.html', {'device': device})


@login_required
def toggle_delete_device(request, device_id):
    """Помітка на видалення (Soft Delete)"""
    device = get_object_or_404(Device, id=device_id)
    device.is_deleted = True
    device.save()
    
    DeviceLog.objects.create(
        device=device,
        user=request.user,
        action="Помічено на видалення (переміщено в кошик)"
    )
    messages.warning(request, "Пристрій переміщено в кошик.")
    return redirect('dashboard')

@login_required
def perform_maintenance(request, device_id):
    """Обробка вікна Технічного Обслуговування (ТО)"""
    if request.method == 'POST':
        device = get_object_or_404(Device, id=device_id)
        work_done = request.POST.get('work_done')
        next_date = request.POST.get('next_date')
        
        # Оновлюємо дати в паспорті пристрою
        device.last_maintenance_date = timezone.now().date()
        if next_date:
            device.next_maintenance_date = next_date
        
        device.save()
        
        # Пишемо в незмінний регістр 1С
        action_text = f"Проведено ТО: {work_done}. Наступне ТО заплановано на {next_date}."
        DeviceLog.objects.create(device=device, user=request.user, action=action_text)
        
        messages.success(request, "Дані про технічне обслуговування успішно збережено!")
        return redirect('device_detail', device_id=device.id)

@login_required
def tickets_list(request):
    """Окрема сторінка (Дашборд) для всіх заявок на ремонт"""
    # Беремо всі заявки, найновіші зверху
    tickets = ServiceTicket.objects.all().order_by('-created_at')
    
    # Рахуємо статистику для красивих плашок
    open_count = tickets.filter(status='open').count()
    in_progress_count = tickets.filter(status='in_progress').count()
    closed_count = tickets.filter(status='closed').count()
    
    context = {
        'tickets': tickets,
        'open_count': open_count,
        'in_progress_count': in_progress_count,
        'closed_count': closed_count,
    }
    return render(request, 'assets/tickets.html', context)


@login_required
def update_ticket(request, ticket_id):
    """Обробка вікна зміни статусу заявки"""
    if request.method == 'POST':
        ticket = get_object_or_404(ServiceTicket, id=ticket_id)
        new_status = request.POST.get('status')
        resolution = request.POST.get('resolution_notes', '')
        
        ticket.status = new_status
        
        # Якщо заявку закрито, записуємо дату і рішення
        if new_status == 'closed':
            ticket.resolved_at = timezone.now()
            ticket.resolution_notes = resolution
            # Можна повернути пристрій в нормальний статус (наприклад, "На складі")
            ticket.device.status = 'in_stock'
            ticket.device.save()
            
        ticket.save()
        
        # Пишемо в історію пристрою
        action_text = f"Оновлено заявку #{ticket.id} -> {ticket.get_status_display()}. {resolution}"
        DeviceLog.objects.create(device=ticket.device, user=request.user, action=action_text)
        
        messages.success(request, f"Статус заявки #{ticket.id} успішно змінено!")
        return redirect('tickets_list')
    
@login_required
def audit_device(request, device_id):
    """Обробка вікна проведення інвентаризації (Аудиту)"""
    if request.method == 'POST':
        device = get_object_or_404(Device, id=device_id)
        actual_status = request.POST.get('actual_status')
        actual_location = request.POST.get('actual_location')
        audit_note = request.POST.get('audit_note', '')

        # Якщо адмін побачив, що комп'ютер в іншому кабінеті, ми це автоматично виправляємо в базі
        if actual_location and actual_location != device.room_number:
            device.room_number = actual_location
            device.save()

        # Пишемо жирний запис в історію
        action_text = f"АУДИТ ПРОВЕДЕНО. Стан: {actual_status}. Локація: {actual_location}. {audit_note}"
        DeviceLog.objects.create(device=device, user=request.user, action=action_text)

        messages.success(request, f"Аудит пристрою {device.inventory_number} успішно проведено та зафіксовано в регістрі!")
        return redirect('device_detail', device_id=device.id)