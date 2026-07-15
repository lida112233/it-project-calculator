from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Customer, Staff, StaffService, Contractor, ContractorService, Equipment, EquipmentService, Project, ProjectResource, Workspace, WorkspaceMembership, CompanyData, UserProfile
from .forms import CustomerForm, StaffForm, ContractorForm, EquipmentForm, ProjectForm
from django.http import JsonResponse
from django.http import HttpResponse
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, Border, Side
from docx import Document
from docx.shared import Pt, Cm
from io import BytesIO
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.units import mm
import os
from django.contrib.auth.models import User
from django.contrib.auth.hashers import make_password


#проекты
@login_required
def project_list(request):
    projects = Project.objects.all()
    return render(request, 'calculator/project_list.html', {'projects': projects})

@login_required
def project_create(request):
    if request.method == 'POST':
        form = ProjectForm(request.POST)
        if form.is_valid():
            project = form.save(commit=False)  # не сохраняем сразу
            # Находим или создаем workspace по умолчанию
            workspace, created = Workspace.objects.get_or_create(
                subdomain='default',
                defaults={
                    'name': 'Основная',
                    'admin': request.user,
                }
            )
            project.workspace = workspace
            project.save()
            messages.success(request, 'Проект создан!')
            return redirect('project_detail', pk=project.id)
    else:
        form = ProjectForm()
    return render(request, 'calculator/project_form.html', {'form': form})


@login_required
def project_detail(request, pk):
    project = get_object_or_404(Project, pk=pk)
    resources = project.resources.all()

    # Считаем итоги, используя методы модели (те же, что в таблице)
    total_cost = 0
    total_with_margin = 0

    for resource in resources:
        cost = resource.get_cost()        # себестоимость из модели
        total = resource.get_total()      # итог с маржой из модели
        total_cost += cost
        total_with_margin += total

    profit = total_with_margin - total_cost
    final_price = total_with_margin * (1 + float(project.tax_rate) / 100)

    user_roles = get_user_roles(request.user)
    is_admin = 'admin' in user_roles
    is_commercial = 'commercial_director' in user_roles
    show_margin = is_admin or is_commercial

    return render(request, 'calculator/project_detail.html', {
        'project': project,
        'resources': resources,
        'total_cost': total_cost,
        'total_with_margin': total_with_margin,
        'profit': profit,
        'final_price': final_price,
        'show_margin': show_margin,  # ← добавили
    })

@login_required
def project_edit(request, pk):
    project = get_object_or_404(Project, pk=pk)
    if request.method == 'POST':
        form = ProjectForm(request.POST, instance=project)
        if form.is_valid():
            form.save()
            messages.success(request, 'Проект обновлен!')
            return redirect('project_detail', pk=project.id)
    else:
        form = ProjectForm(instance=project)
    return render(request, 'calculator/project_form.html', {'form': form, 'project': project})

@login_required
def project_delete(request, pk):
    project = get_object_or_404(Project, pk=pk)
    project.delete()
    messages.success(request, 'Проект удален!')
    return redirect('project_list')

#заказчики
@login_required
def customer_list(request):
    customers = Customer.objects.all()
    return render(request, 'calculator/customer_list.html', {'customers': customers})


@login_required
def customer_create(request):
    if request.method == 'POST':
        form = CustomerForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Заказчик успешно создан!')
            return redirect('customer_list')
    else:
        form = CustomerForm()
    return render(request, 'calculator/customer_form.html', {'form': form})


@login_required
def customer_edit(request, pk):
    customer = get_object_or_404(Customer, pk=pk)
    if request.method == 'POST':
        form = CustomerForm(request.POST, instance=customer)
        if form.is_valid():
            form.save()
            messages.success(request, 'Заказчик обновлен!')
            return redirect('customer_list')
    else:
        form = CustomerForm(instance=customer)
    return render(request, 'calculator/customer_form.html', {'form': form})


@login_required
def customer_delete(request, pk):
    customer = get_object_or_404(Customer, pk=pk)
    customer.delete()
    messages.success(request, 'Заказчик удален!')
    return redirect('customer_list')


#сотрудники
@login_required
def staff_list(request):
    staff_list = Staff.objects.all()
    return render(request, 'calculator/staff_list.html', {'staff_list': staff_list})


@login_required
def staff_create(request):
    if request.method == 'POST':
        form = StaffForm(request.POST)
        if form.is_valid():
            staff = form.save()
            # Обработка услуг
            service_names = request.POST.getlist('service_name')
            service_units = request.POST.getlist('service_unit')
            service_prices = request.POST.getlist('service_price')

            for i in range(len(service_names)):
                if service_names[i].strip():
                    StaffService.objects.create(
                        staff=staff,
                        name=service_names[i],
                        unit=service_units[i],
                        custom_price=service_prices[i] if service_prices[i] else None
                    )

            messages.success(request, 'Сотрудник создан!')
            return redirect('staff_list')
    else:
        form = StaffForm()
    return render(request, 'calculator/staff_form.html', {'form': form})


@login_required
def staff_edit(request, pk):
    staff = get_object_or_404(Staff, pk=pk)
    if request.method == 'POST':
        form = StaffForm(request.POST, instance=staff)
        if form.is_valid():
            staff = form.save()
            # Удаляем старые услуги и создаем новые
            staff.services.all().delete()
            service_names = request.POST.getlist('service_name')
            service_units = request.POST.getlist('service_unit')
            service_prices = request.POST.getlist('service_price')

            for i in range(len(service_names)):
                if service_names[i].strip():
                    StaffService.objects.create(
                        staff=staff,
                        name=service_names[i],
                        unit=service_units[i],
                        custom_price=service_prices[i] if service_prices[i] else None
                    )

            messages.success(request, 'Сотрудник обновлен!')
            return redirect('staff_list')
    else:
        form = StaffForm(instance=staff)
    return render(request, 'calculator/staff_form.html', {
        'form': form,
        'staff': staff,
        'services': staff.services.all(),
    })


@login_required
def staff_delete(request, pk):
    staff = get_object_or_404(Staff, pk=pk)
    staff.delete()
    messages.success(request, 'Сотрудник удален!')
    return redirect('staff_list')

#исполнители
@login_required
def contractor_list(request):
    contractors = Contractor.objects.all()
    return render(request, 'calculator/contractor_list.html', {'contractors': contractors})


@login_required
def contractor_create(request):
    if request.method == 'POST':
        form = ContractorForm(request.POST)
        if form.is_valid():
            contractor = form.save()

            # Обработка услуг исполнителя
            service_names = request.POST.getlist('service_name')
            service_units = request.POST.getlist('service_unit')
            service_prices = request.POST.getlist('service_price')

            for i in range(len(service_names)):
                if service_names[i].strip():
                    ContractorService.objects.create(
                        contractor=contractor,
                        name=service_names[i],
                        unit=service_units[i],
                        price_per_unit=service_prices[i] if service_prices[i] else 0,
                    )

            messages.success(request, 'Исполнитель создан!')
            return redirect('contractor_list')
    else:
        form = ContractorForm()
    return render(request, 'calculator/contractor_form.html', {'form': form})


@login_required
def contractor_edit(request, pk):
    contractor = get_object_or_404(Contractor, pk=pk)
    if request.method == 'POST':
        form = ContractorForm(request.POST, instance=contractor)
        if form.is_valid():
            contractor = form.save()

            # Удаляем старые услуги и создаем новые
            contractor.services.all().delete()
            service_names = request.POST.getlist('service_name')
            service_units = request.POST.getlist('service_unit')
            service_prices = request.POST.getlist('service_price')

            for i in range(len(service_names)):
                if service_names[i].strip():
                    ContractorService.objects.create(
                        contractor=contractor,
                        name=service_names[i],
                        unit=service_units[i],
                        price_per_unit=service_prices[i] if service_prices[i] else 0,
                    )

            messages.success(request, 'Исполнитель обновлен!')
            return redirect('contractor_list')
    else:
        form = ContractorForm(instance=contractor)
    return render(request, 'calculator/contractor_form.html', {
        'form': form,
        'contractor': contractor,
        'services': contractor.services.all(),
    })


@login_required
def contractor_delete(request, pk):
    contractor = get_object_or_404(Contractor, pk=pk)
    contractor.delete()
    messages.success(request, 'Исполнитель удален!')
    return redirect('contractor_list')


#Оборудование
@login_required
def equipment_list(request):
    equipment_list = Equipment.objects.all()
    return render(request, 'calculator/equipment_list.html', {'equipment_list': equipment_list})


@login_required
def equipment_create(request):
    if request.method == 'POST':
        form = EquipmentForm(request.POST)
        if form.is_valid():
            equipment = form.save()

            # Обработка услуг
            service_names = request.POST.getlist('service_name')
            service_units = request.POST.getlist('service_unit')
            service_prices = request.POST.getlist('service_price')

            for i in range(len(service_names)):
                if service_names[i].strip():
                    EquipmentService.objects.create(
                        equipment=equipment,
                        name=service_names[i],
                        unit=service_units[i],
                        price_per_unit=service_prices[i] if service_prices[i] else 0,
                    )

            messages.success(request, 'Оборудование создано!')
            return redirect('equipment_list')
    else:
        form = EquipmentForm()
    return render(request, 'calculator/equipment_form.html', {'form': form})


@login_required
def equipment_edit(request, pk):
    equipment = get_object_or_404(Equipment, pk=pk)
    if request.method == 'POST':
        form = EquipmentForm(request.POST, instance=equipment)
        if form.is_valid():
            equipment = form.save()

            equipment.services.all().delete()
            service_names = request.POST.getlist('service_name')
            service_units = request.POST.getlist('service_unit')
            service_prices = request.POST.getlist('service_price')

            for i in range(len(service_names)):
                if service_names[i].strip():
                    EquipmentService.objects.create(
                        equipment=equipment,
                        name=service_names[i],
                        unit=service_units[i],
                        price_per_unit=service_prices[i] if service_prices[i] else 0,
                    )

            messages.success(request, 'Оборудование обновлено!')
            return redirect('equipment_list')
    else:
        form = EquipmentForm(instance=equipment)
    return render(request, 'calculator/equipment_form.html', {
        'form': form,
        'equipment': equipment,
        'services': equipment.services.all(),
    })


@login_required
def equipment_delete(request, pk):
    equipment = get_object_or_404(Equipment, pk=pk)
    equipment.delete()
    messages.success(request, 'Оборудование удалено!')
    return redirect('equipment_list')

from django.contrib.auth.models import User
from django.contrib.auth.hashers import make_password

# Пользователи
@login_required
def user_list(request):
    users = User.objects.all().select_related('profile')
    return render(request, 'calculator/user_list.html', {'users': users})


@login_required
def user_create(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        email = request.POST.get('email')
        position = request.POST.get('position')
        roles = request.POST.getlist('roles')

        user = User.objects.create(
            username=username,
            password=make_password(password),
            first_name=first_name,
            last_name=last_name,
            email=email,
        )

        UserProfile.objects.create(
            user=user,
            position=position,
            roles=roles,
        )

        # Рабочие области
        workspace_ids = request.POST.getlist('workspace_ids')
        permissions = request.POST.getlist('workspace_permissions')
        for i in range(len(workspace_ids)):
            if workspace_ids[i]:
                WorkspaceMembership.objects.create(
                    user=user,
                    workspace_id=int(workspace_ids[i]),
                    permission=permissions[i] if i < len(permissions) else 'view',
                )

        messages.success(request, 'Пользователь создан!')
        return redirect('user_list')

    workspaces = Workspace.objects.all()
    return render(request, 'calculator/user_form.html', {'workspaces': workspaces})


@login_required
def user_edit(request, pk):
    user = get_object_or_404(User, pk=pk)
    profile, created = UserProfile.objects.get_or_create(user=user)

    if request.method == 'POST':
        user.username = request.POST.get('username', user.username)
        if request.POST.get('password'):
            user.password = make_password(request.POST.get('password'))
        user.first_name = request.POST.get('first_name', user.first_name)
        user.last_name = request.POST.get('last_name', user.last_name)
        user.email = request.POST.get('email', user.email)
        user.save()

        profile.position = request.POST.get('position', profile.position)
        profile.roles = request.POST.getlist('roles')
        profile.save()

        # Обновляем рабочие области
        user.memberships.all().delete()
        workspace_ids = request.POST.getlist('workspace_ids')
        permissions = request.POST.getlist('workspace_permissions')
        for i in range(len(workspace_ids)):
            if workspace_ids[i]:
                WorkspaceMembership.objects.create(
                    user=user,
                    workspace_id=int(workspace_ids[i]),
                    permission=permissions[i] if i < len(permissions) else 'view',
                )

        messages.success(request, 'Пользователь обновлен!')
        return redirect('user_list')

    workspaces = Workspace.objects.all()
    return render(request, 'calculator/user_form.html', {
        'user_obj': user,
        'profile': profile,
        'workspaces': workspaces,
    })


@login_required
def user_delete(request, pk):
    user = get_object_or_404(User, pk=pk)
    if user == request.user:
        messages.error(request, 'Нельзя удалить самого себя!')
    else:
        user.delete()
        messages.success(request, 'Пользователь удален!')
    return redirect('user_list')

# Рабочие области
@login_required
def workspace_list(request):
    workspaces = Workspace.objects.all()
    return render(request, 'calculator/workspace_list.html', {'workspaces': workspaces})


@login_required
def workspace_create(request):
    if request.method == 'POST':
        workspace = Workspace.objects.create(
            name=request.POST.get('name'),
            subdomain=request.POST.get('subdomain'),
            admin_id=request.POST.get('admin'),
        )
        messages.success(request, 'Рабочая область создана!')
        return redirect('workspace_list')
    users = User.objects.all()
    return render(request, 'calculator/workspace_form.html', {'users': users})


@login_required
def workspace_edit(request, pk):
    workspace = get_object_or_404(Workspace, pk=pk)
    if request.method == 'POST':
        workspace.name = request.POST.get('name')
        workspace.subdomain = request.POST.get('subdomain')
        workspace.admin_id = request.POST.get('admin')
        workspace.save()
        messages.success(request, 'Рабочая область обновлена!')
        return redirect('workspace_list')
    users = User.objects.all()
    return render(request, 'calculator/workspace_form.html', {'workspace': workspace, 'users': users})


@login_required
def workspace_delete(request, pk):
    workspace = get_object_or_404(Workspace, pk=pk)
    workspace.delete()
    messages.success(request, 'Рабочая область удалена!')
    return redirect('workspace_list')

#данные компании
@login_required
def company_data(request):
    return render(request, 'calculator/company_data.html')



def api_services(request):
    """Возвращает JSON со списком услуг нужного типа"""
    resource_type = request.GET.get('type')
    data = []

    if resource_type == 'staff':
        services = StaffService.objects.select_related('staff').all()
        for service in services:
            data.append({
                'id': service.id,
                'name': f"{service.staff.last_name} {service.staff.first_name} — {service.name}",
                'price': str(service.get_price()),
                'unit': service.unit,
                'unit_display': service.get_unit_display(),
            })

    elif resource_type == 'contractor':
        services = ContractorService.objects.select_related('contractor').all()
        for service in services:
            data.append({
                'id': service.id,
                'name': f"{service.contractor.last_name} {service.contractor.first_name} — {service.name}",
                'price': str(service.price_per_unit),
                'unit': service.unit,
                'unit_display': service.get_unit_display(),
            })

    elif resource_type == 'equipment':
        services = EquipmentService.objects.select_related('equipment').all()
        for service in services:
            data.append({
                'id': service.id,
                'name': f"{service.equipment.name} — {service.name}",
                'price': str(service.price_per_unit),
                'unit': service.unit,
                'unit_display': service.get_unit_display(),
            })

    return JsonResponse(data, safe=False)


def calculate_resource_cost(resource):
    if resource.resource_type == 'staff':
        service = StaffService.objects.get(id=resource.service_id)
        if service.unit == 'hour':
            days = resource.quantity / 8
        else:
            days = resource.quantity
        return service.get_price() * days

    elif resource.resource_type == 'contractor':
        service = ContractorService.objects.get(id=resource.service_id)
        base = resource.quantity * service.price_per_unit
        tax = base * (service.contractor.tax_rate / 100)
        return base + tax

    elif resource.resource_type == 'equipment':
        service = EquipmentService.objects.get(id=resource.service_id)
        return resource.quantity * service.price_per_unit

    return 0

@login_required
def resource_add(request, project_pk):
    project = get_object_or_404(Project, pk=project_pk)

    if request.method == 'POST':
        resource = ProjectResource()
        resource.project = project
        resource.resource_type = request.POST.get('resource_type')
        resource.service_id = int(request.POST.get('service_id', 0))
        resource.name = request.POST.get('name')
        resource.quantity = float(request.POST.get('quantity', 0))
        resource.start_date = request.POST.get('start_date')
        resource.end_date = request.POST.get('end_date')
        resource.margin_percent = float(request.POST.get('margin_percent', 0))

        resource.save()
        messages.success(request, 'Ресурс добавлен!')
        return redirect('project_detail', pk=project.pk)

    return render(request, 'calculator/resource_form.html', {
        'project': project,
    })


@login_required
def resource_edit(request, pk):
    """Редактирование ресурса"""
    resource = get_object_or_404(ProjectResource, pk=pk)

    if request.method == 'POST':
        resource.resource_type = request.POST.get('resource_type')
        resource.service_id = int(request.POST.get('service_id', 0))
        resource.name = request.POST.get('name')
        resource.quantity = float(request.POST.get('quantity', 0))
        resource.start_date = request.POST.get('start_date')
        resource.end_date = request.POST.get('end_date')
        resource.margin_percent = float(request.POST.get('margin_percent', 0))
        resource.save()
        messages.success(request, 'Ресурс обновлен!')
        return redirect('project_detail', pk=resource.project.pk)

    return render(request, 'calculator/resource_form.html', {
        'project': resource.project,
        'resource': resource,
    })


@login_required
def resource_delete(request, pk):
    """Удаление ресурса"""
    resource = get_object_or_404(ProjectResource, pk=pk)
    project_pk = resource.project.pk
    resource.delete()
    messages.success(request, 'Ресурс удален!')
    return redirect('project_detail', pk=project_pk)

# работа с документами
def generate_kp_pdf(project, resources, total_with_margin, final_price):
    """Генерация PDF для КП"""
    buffer = BytesIO()
    p = canvas.Canvas(buffer, pagesize=A4)

    # Пытаемся подключить шрифт с кириллицей
    try:
        # Для Windows
        font_path = "C:/Windows/Fonts/arial.ttf"
        pdfmetrics.registerFont(TTFont('Arial', font_path))
        p.setFont('Arial', 12)
    except:
        # Если шрифт не найден — используем встроенный (без кириллицы)
        p.setFont("Helvetica", 12)

    y = 800  # начальная позиция сверху

    p.drawString(50, y, f"Коммерческое предложение")
    y -= 20
    p.drawString(50, y, f"Проект: {project.name}")
    y -= 20
    if project.customer:
        p.drawString(50, y, f"Заказчик: {project.customer}")
        y -= 20
    p.drawString(50, y, f"Дата: {project.start_date} — {project.end_date}")
    y -= 40

    # Таблица
    p.drawString(50, y, "Услуга")
    p.drawString(300, y, "Кол-во")
    p.drawString(400, y, "Стоимость")
    y -= 20

    for resource in resources:
        p.drawString(50, y, resource.name)
        p.drawString(300, y, str(resource.quantity))
        p.drawString(400, y, f"{resource.get_total():.2f} руб")
        y -= 20

    y -= 10
    p.drawString(300, y, "Итого с маржой:")
    p.drawString(400, y, f"{total_with_margin:.2f} руб")
    y -= 20
    p.drawString(300, y, f"Налог ({project.tax_rate}%):")
    p.drawString(400, y, f"{final_price - total_with_margin:.2f} руб")
    y -= 20
    p.drawString(300, y, "Итого к оплате:")
    p.drawString(400, y, f"{final_price:.2f} руб")

    p.showPage()
    p.save()
    buffer.seek(0)
    return buffer


def generate_kp_excel(project, resources, total_with_margin, final_price):
    """Генерация Excel для КП"""
    wb = Workbook()
    ws = wb.active
    ws.title = "Коммерческое предложение"

    # Заголовок
    ws['A1'] = f"Коммерческое предложение: {project.name}"
    ws['A1'].font = Font(bold=True, size=14)

    if project.customer:
        ws['A2'] = f"Заказчик: {project.customer}"

    ws['A4'] = "Услуга"
    ws['B4'] = "Количество"
    ws['C4'] = "Стоимость, руб"

    row = 5
    for resource in resources:
        ws.cell(row=row, column=1, value=resource.name)
        ws.cell(row=row, column=2, value=float(resource.quantity))
        ws.cell(row=row, column=3, value=resource.get_total())
        row += 1

    row += 1
    ws.cell(row=row, column=1, value="Итого с маржой:")
    ws.cell(row=row, column=3, value=total_with_margin)
    row += 1
    ws.cell(row=row, column=1, value=f"Налог ({project.tax_rate}%):")
    ws.cell(row=row, column=3, value=final_price - total_with_margin)
    row += 1
    ws.cell(row=row, column=1, value="Итого к оплате:")
    ws.cell(row=row, column=3, value=final_price)
    ws.cell(row=row, column=1).font = Font(bold=True)

    buffer = BytesIO()
    wb.save(buffer)
    buffer.seek(0)
    return buffer


def generate_kp_word(project, resources, total_with_margin, final_price):
    """Генерация Word для КП"""
    doc = Document()

    doc.add_heading(f"Коммерческое предложение: {project.name}", level=1)

    if project.customer:
        doc.add_paragraph(f"Заказчик: {project.customer}")

    doc.add_paragraph(f"Дата: {project.start_date} — {project.end_date}")

    # Таблица
    table = doc.add_table(rows=1, cols=3)
    table.style = 'Table Grid'

    headers = table.rows[0].cells
    headers[0].text = "Услуга"
    headers[1].text = "Количество"
    headers[2].text = "Стоимость, руб"

    for resource in resources:
        row = table.add_row()
        row.cells[0].text = resource.name
        row.cells[1].text = str(resource.quantity)
        row.cells[2].text = f"{resource.get_total():.2f}"

    doc.add_paragraph(f"Итого с маржой: {total_with_margin:.2f} руб")
    doc.add_paragraph(f"Налог ({project.tax_rate}%): {final_price - total_with_margin:.2f} руб")
    doc.add_paragraph(f"Итого к оплате: {final_price:.2f} руб").bold = True

    buffer = BytesIO()
    doc.save(buffer)
    buffer.seek(0)
    return buffer


@login_required
def project_kp(request, pk, format):
    """Генерация Коммерческого предложения"""
    project = get_object_or_404(Project, pk=pk)
    resources = project.resources.all()

    total_with_margin = sum(r.get_total() for r in resources)
    final_price = total_with_margin * (1 + float(project.tax_rate) / 100)

    if format == 'pdf':
        buffer = generate_kp_pdf(project, resources, total_with_margin, final_price)
        response = HttpResponse(buffer, content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="KP_{project.name}.pdf"'
    elif format == 'excel':
        buffer = generate_kp_excel(project, resources, total_with_margin, final_price)
        response = HttpResponse(buffer, content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
        response['Content-Disposition'] = f'attachment; filename="KP_{project.name}.xlsx"'
    elif format == 'word':
        buffer = generate_kp_word(project, resources, total_with_margin, final_price)
        response = HttpResponse(buffer, content_type='application/vnd.openxmlformats-officedocument.wordprocessingml.document')
        response['Content-Disposition'] = f'attachment; filename="KP_{project.name}.docx"'
    else:
        return HttpResponse("Неверный формат", status=400)

    return response

@login_required
def project_nma(request, pk, format):
    """Генерация стоимости Нематериального актива (без маржи)"""
    project = get_object_or_404(Project, pk=pk)
    resources = project.resources.all()

    total_cost = sum(r.get_cost() for r in resources)

    if format == 'pdf':
        buffer = BytesIO()
        p = canvas.Canvas(buffer, pagesize=A4)
        try:
            font_path = "C:/Windows/Fonts/arial.ttf"
            pdfmetrics.registerFont(TTFont('Arial', font_path))
            p.setFont('Arial', 12)
        except:
            p.setFont("Helvetica", 12)

        y = 800
        p.drawString(50, y, f"Стоимость нематериального актива")
        y -= 20
        p.drawString(50, y, f"Проект: {project.name}")
        y -= 20
        p.drawString(50, y, f"Срок: {project.start_date} — {project.end_date}")
        y -= 40

        p.drawString(50, y, "Ресурс")
        p.drawString(300, y, "Кол-во")
        p.drawString(400, y, "Себестоимость")
        y -= 20

        for resource in resources:
            p.drawString(50, y, resource.name)
            p.drawString(300, y, str(resource.quantity))
            p.drawString(400, y, f"{resource.get_cost():.2f} руб")
            y -= 20

        y -= 10
        p.drawString(300, y, "Итого себестоимость:")
        p.drawString(400, y, f"{total_cost:.2f} руб")

        p.showPage()
        p.save()
        buffer.seek(0)
        response = HttpResponse(buffer, content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="NMA_{project.name}.pdf"'
        return response

    elif format == 'excel':
        wb = Workbook()
        ws = wb.active
        ws.title = "НМА"
        ws['A1'] = f"Стоимость НМА: {project.name}"
        ws['A1'].font = Font(bold=True, size=14)
        ws['A3'] = "Ресурс"
        ws['B3'] = "Количество"
        ws['C3'] = "Себестоимость, руб"

        row = 4
        for resource in resources:
            ws.cell(row=row, column=1, value=resource.name)
            ws.cell(row=row, column=2, value=float(resource.quantity))
            ws.cell(row=row, column=3, value=resource.get_cost())
            row += 1

        row += 1
        ws.cell(row=row, column=1, value="Итого себестоимость:")
        ws.cell(row=row, column=3, value=total_cost)
        ws.cell(row=row, column=1).font = Font(bold=True)

        buffer = BytesIO()
        wb.save(buffer)
        buffer.seek(0)
        response = HttpResponse(buffer, content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
        response['Content-Disposition'] = f'attachment; filename="NMA_{project.name}.xlsx"'
        return response

    elif format == 'word':
        doc = Document()
        doc.add_heading(f"Стоимость НМА: {project.name}", level=1)
        doc.add_paragraph(f"Срок: {project.start_date} — {project.end_date}")

        table = doc.add_table(rows=1, cols=3)
        table.style = 'Table Grid'
        headers = table.rows[0].cells
        headers[0].text = "Ресурс"
        headers[1].text = "Количество"
        headers[2].text = "Себестоимость, руб"

        for resource in resources:
            row = table.add_row()
            row.cells[0].text = resource.name
            row.cells[1].text = str(resource.quantity)
            row.cells[2].text = f"{resource.get_cost():.2f}"

        doc.add_paragraph(f"Итого себестоимость: {total_cost:.2f} руб").bold = True

        buffer = BytesIO()
        doc.save(buffer)
        buffer.seek(0)
        response = HttpResponse(buffer, content_type='application/vnd.openxmlformats-officedocument.wordprocessingml.document')
        response['Content-Disposition'] = f'attachment; filename="NMA_{project.name}.docx"'
        return response

    return HttpResponse("Неверный формат", status=400)

def get_user_roles(user):
    """Возвращает список ролей пользователя"""
    try:
        profile = user.profile
        return profile.roles if profile.roles else []
    except:
        return []

# Данные компании
@login_required
def company_data(request):
    company = CompanyData.objects.first()

    if request.method == 'POST':
        if not company:
            company = CompanyData()
        company.name = request.POST.get('name')
        company.director_full_name = request.POST.get('director_full_name')
        company.director_position = request.POST.get('director_position')
        company.contact_phone = request.POST.get('contact_phone')
        company.contact_email = request.POST.get('contact_email')
        if request.FILES.get('logo'):
            company.logo = request.FILES.get('logo')
        company.save()
        messages.success(request, 'Настройки сохранены!')
        return redirect('company_data')

    return render(request, 'calculator/company_data.html', {'company': company})

# ТЗ
@login_required
def project_edit_technical_task(request, pk):
    project = get_object_or_404(Project, pk=pk)
    if request.method == 'POST':
        project.technical_task = request.POST.get('technical_task')
        project.save()
        messages.success(request, 'ТЗ обновлено!')
    return redirect('project_detail', pk=project.pk)