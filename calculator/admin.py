from django.contrib import admin
from calculator.models import CompanyData, UserProfile, Workspace, WorkspaceMembership, Customer, Staff, StaffService, ContractorService, Contractor, Equipment, EquipmentService, Project, ProjectResource

#данные компании
@admin.register(CompanyData)
class CompanyDataAdmin(admin.ModelAdmin):
    list_display = ['name', 'director_full_name', 'contact_phone', 'contact_email']
    #list_display - какие колонки показывать в таблице

#профиль пользователя
@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'position', 'phone', 'get_roles']

    #obj - конкретная запись из БД (один userprofile)
    def get_roles(self, obj):
        return ', '.join(obj.roles) if obj.roles else '-'
    get_roles.short_description = 'Роли'
    #это задает заголовок колонки в таблице админки, без нее колонка называлась бы Get Roles

#рабочая область
@admin.register(Workspace)
class WorkspaceAdmin(admin.ModelAdmin):
    list_display = ['name', 'subdomain', 'admin']


#участники рабочей области
@admin.register(WorkspaceMembership)
class WorkspaceMembershipAdmin(admin.ModelAdmin):
    list_display = ['user', 'workspace', 'permission']


#заказчики
@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ['customer_type', 'get_display_name', 'inn', 'email', 'phone', 'created_at']
    search_fields = ['inn', 'company_name', 'full_name']
    #search_fields - по каким полям работает поиск

    def get_display_name(self, obj):
        #вывод названия или фио в зависимости от типа заказчика
        if obj.customer_type == 'individual':
            return obj.full_name or '-'
        return obj.company_name or '-'
    get_display_name.short_description = 'Название / ФИО'


#сотрудники и их услуги
class StaffServiceInline(admin.TabularInline):
    #встроенная таблица - услуги сотрудника отображаются в его карточке (позволяет редактировать услуги сотрудника прямо внутри его карточки)
    model = StaffService
    extra = 1  #одна пустая строка для добавления новой услуги


@admin.register(Staff)
class StaffAdmin(admin.ModelAdmin):
    list_display = ['last_name', 'first_name', 'position', 'monthly_salary', 'tax_rate']
    inlines = [StaffServiceInline]  #подключаем встроенную таблицу услуг


#исполнители и их услуги
class ContractorServiceInline(admin.TabularInline):
    model = ContractorService
    extra = 1


@admin.register(Contractor)
class ContractorAdmin(admin.ModelAdmin):
    list_display = ['last_name', 'first_name', 'contractor_type', 'tax_rate']
    inlines = [ContractorServiceInline]


#оборудование и его услуги
class EquipmentServiceInline(admin.TabularInline):
    model = EquipmentService
    extra = 1


@admin.register(Equipment)
class EquipmentAdmin(admin.ModelAdmin):
    list_display = ['name', 'equipment_type', 'min_rent_cost']
    inlines = [EquipmentServiceInline]


#проект и его ресурсы
class ProjectResourceInline(admin.TabularInline):
    model = ProjectResource
    extra = 0  #не показывать пустые строки


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ['name', 'status', 'workspace', 'customer', 'start_date', 'end_date', 'created_at']
    inlines = [ProjectResourceInline]


#отдельно ресурсы проекта
@admin.register(ProjectResource)
class ProjectResourceAdmin(admin.ModelAdmin):
    list_display = ['name', 'project', 'resource_type', 'quantity', 'margin_percent']
