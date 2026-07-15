from django.db import models
from django.contrib.auth.models import User

#данные компании
class CompanyData(models.Model):
    name = models.CharField(max_length=255, verbose_name="Название компании")
    director_full_name = models.CharField(max_length=500, verbose_name='ФИО Руководителя')
    director_position = models.CharField(max_length=255, verbose_name="Должность руководителя")
    logo = models.ImageField(upload_to='logo/', verbose_name='Логотип', blank=True, null=True)
    contact_phone = models.CharField(max_length=20, verbose_name="Контактный телефон")
    contact_email = models.EmailField(max_length=255, verbose_name="Контактный email")

    class Meta:
        verbose_name = "Данные компании"
        verbose_name_plural = "Данные компании"

    #эта функция гарантирует, что у компании один набор данных, попытка создать второй обновит первый
    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name

#профиль пользователя
class UserProfile(models.Model):
    #related_name нужен, чтобы писать не user.userprofile, а user.profile при запросе данных
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile', verbose_name="Пользователь")
    middle_name = models.CharField(max_length=100, blank=True, null=True, verbose_name="Отчество")
    position = models.CharField(max_length=255, blank=True, null=True, verbose_name="Должность")
    phone = models.CharField(max_length=20, blank=True, null=True, verbose_name="Телефон")
    roles = models.JSONField(default=list, blank=True, verbose_name="Роли", help_text='Список ролей: например ["admin", "accountant", "hr"]')

    class Meta:
        verbose_name = "Профиль пользователя"
        verbose_name_plural = "Профили пользователей"

    def __str__(self):
        return f"Профиль: {self.user.get_full_name()}"

#рабочая область
class Workspace(models.Model):
    name = models.CharField(max_length=255, verbose_name="Название")
    subdomain = models.SlugField(max_length=100, unique=True, verbose_name="Поддомен", help_text="Короткое название латиницей: например mobile")
    admin = models.ForeignKey( User, on_delete=models.PROTECT, related_name='admin_workspaces', verbose_name="Администратор")

    class Meta:
        verbose_name = "Рабочая область"
        verbose_name_plural = "Рабочие области"

    def __str__(self):
        return self.name


#участники рабочей области
class WorkspaceMembership(models.Model):
    #choices — это ограничения возможных значений поля (как выпадающий список)
    PERMISSION_CHOICES = [('view', 'Просмотр'), ('edit', 'Редактирование')]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='memberships', verbose_name="Пользователь")
    workspace = models.ForeignKey(Workspace, on_delete=models.CASCADE, related_name='memberships', verbose_name="Рабочая область")
    permission = models.CharField(max_length=20, choices=PERMISSION_CHOICES, default='view', verbose_name="Права")

    class Meta:
        verbose_name = "Участник рабочей области"
        verbose_name_plural = "Участники рабочих областей"
        #нельзя добавить одного пользователя в ту же рабочую область больше одного раза
        unique_together = ['user', 'workspace']

    def __str__(self):
        #Для поля с choices get_permission_display() возвращает человеческое название вместо кода (для 'view' вернет 'Просмотр', для 'edit' - 'Редактирование')
        return f"{self.user} — {self.workspace} ({self.get_permission_display()})"


#заказчик
class Customer(models.Model):
    TYPE_CHOICES = [
        ('individual', 'Физическое лицо'),
        ('entrepreneur', 'Индивидуальный предприниматель'),
        ('legal', 'Юридическое лицо'),
    ]

    customer_type = models.CharField(max_length=20, choices=TYPE_CHOICES, verbose_name="Тип заказчика")
    inn = models.CharField(max_length=12, unique=True, verbose_name="ИНН")

    # Для ИП и Юрлиц
    company_name = models.CharField(max_length=500, blank=True, null=True, verbose_name="Название организации")
    # Только для Юрлиц
    director_full_name = models.CharField(max_length=500, blank=True, null=True, verbose_name="ФИО руководителя")
    # Только для Физлиц
    full_name = models.CharField(max_length=500, blank=True, null=True, verbose_name="ФИО")
    email = models.EmailField(blank=True, null=True, verbose_name="Email")
    phone = models.CharField(max_length=20, blank=True, null=True, verbose_name="Телефон")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")

    class Meta:
        verbose_name = "Заказчик"
        verbose_name_plural = "Реестр заказчиков"

    #возврат инн - запасной вариант
    def __str__(self):
        if self.customer_type == 'individual':
            return self.full_name or self.inn
        return self.company_name or self.inn


#сотрудник
class Staff(models.Model):
    last_name = models.CharField(max_length=100, verbose_name="Фамилия")
    first_name = models.CharField(max_length=100, verbose_name="Имя")
    middle_name = models.CharField(max_length=100, blank=True, null=True, verbose_name="Отчество")
    position = models.CharField(max_length=255, verbose_name="Должность")
    monthly_salary = models.DecimalField(max_digits=12, decimal_places=2, verbose_name="Заработная плата в месяц, руб")
    tax_rate = models.DecimalField(max_digits=5, decimal_places=2, verbose_name="Налоговая ставка, %", help_text="Например: 30.2 или 7.6")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Сотрудник"
        verbose_name_plural = "Реестр сотрудников"

    def __str__(self):
        return f"{self.last_name} {self.first_name} — {self.position}"

    #по упрощенной формуле (рабочих дней в среднем 21); sr = cwd * ((zp + (zp * ns))/cwd)
    def daily_cost(self):
        working_days = 21
        total_monthly = self.monthly_salary + (self.monthly_salary * self.tax_rate / 100)
        return total_monthly / working_days


#услуги сотрудника
class StaffService(models.Model):
    UNIT_CHOICES = [('hour', 'Часы'), ('day', 'Дни'), ('fixed', 'Полная стоимость')]

    staff = models.ForeignKey(Staff, on_delete=models.CASCADE, related_name='services', verbose_name="Сотрудник")
    name = models.CharField(max_length=500, verbose_name="Название услуги")
    unit = models.CharField(max_length=10, choices=UNIT_CHOICES, verbose_name="Единица измерения")
    custom_price = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True, verbose_name="Цена за единицу", help_text="Оставьте пустым для автоматического расчета от оклада")

    class Meta:
        verbose_name = "Услуга сотрудника"
        verbose_name_plural = "Услуги сотрудников"

    def __str__(self):
        return f"{self.staff}: {self.name}"

    def get_price(self):
        if self.custom_price:
            return self.custom_price
        return self.staff.daily_cost()


#исполнитель
class Contractor(models.Model):
    TYPE_CHOICES = [('gph', 'ГПХ'), ('npd', 'НПД')]

    last_name = models.CharField(max_length=100, verbose_name="Фамилия")
    first_name = models.CharField(max_length=100, verbose_name="Имя")
    middle_name = models.CharField(max_length=100, blank=True, null=True, verbose_name="Отчество")
    contractor_type = models.CharField(max_length=10, choices=TYPE_CHOICES, verbose_name="Тип оформления")
    tax_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0, verbose_name="Налоговая ставка, %", help_text="Для НПД = 0, для ГПХ вписывается вручную (например, 30.2)")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Исполнитель"
        verbose_name_plural = "Реестр исполнителей"

    def __str__(self):
        return f"{self.last_name} {self.first_name} ({self.get_contractor_type_display()})"


#услуги исполнителя
class ContractorService(models.Model):
    UNIT_CHOICES = [('hour', 'Часы'), ('day', 'Дни'), ('fixed', 'Полная стоимость')]

    contractor = models.ForeignKey(Contractor, on_delete=models.CASCADE, related_name='services', verbose_name="Исполнитель")
    name = models.CharField(max_length=500, verbose_name="Название услуги")
    unit = models.CharField(max_length=10, choices=UNIT_CHOICES, verbose_name="Единица измерения")
    price_per_unit = models.DecimalField(max_digits=12, decimal_places=2, verbose_name="Цена за единицу, руб")

    class Meta:
        verbose_name = "Услуга исполнителя"
        verbose_name_plural = "Услуги исполнителей"

    def __str__(self):
        return f"{self.contractor}: {self.name}"

    #su = ((cez * suz) + ((cez * suz) * ns))
    def calculate_cost(self, quantity):
        base = quantity * self.price_per_unit
        tax = base * (self.contractor.tax_rate / 100)
        return base + tax

#оборудование
class Equipment(models.Model):
    TYPE_CHOICES = [('own', 'Собственное'), ('rent', 'В аренде')]

    name = models.CharField(max_length=255, verbose_name="Название")
    description = models.TextField(blank=True, null=True, verbose_name="Описание")
    equipment_type = models.CharField(max_length=10, choices=TYPE_CHOICES, verbose_name="Тип")
    min_rent_cost = models.DecimalField(max_digits=12, decimal_places=2, default=0, verbose_name="Минимальная стоимость аренды, руб", help_text="Актуально, если выбрано «В аренде»")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Оборудование"
        verbose_name_plural = "Реестр оборудования"

    def __str__(self):
        return self.name


#услуги оборудования
class EquipmentService(models.Model):
    UNIT_CHOICES = [('hour', 'Часы'), ('day', 'Дни'), ('fixed', 'Полная стоимость')]

    equipment = models.ForeignKey(Equipment, on_delete=models.CASCADE, related_name='services', verbose_name="Оборудование")
    name = models.CharField(max_length=500, verbose_name="Название услуги")
    unit = models.CharField(max_length=10, choices=UNIT_CHOICES, verbose_name="Единица измерения")
    price_per_unit = models.DecimalField(max_digits=12, decimal_places=2, verbose_name="Цена за единицу, руб")

    class Meta:
        verbose_name = "Услуга оборудования"
        verbose_name_plural = "Услуги оборудования"

    def __str__(self):
        return f"{self.equipment}: {self.name}"

    #su = ((cez * soz))
    def calculate_cost(self, quantity):
        return quantity * self.price_per_unit


#страница управления проектом
class Project(models.Model):
    STATUS_CHOICES = [('draft', 'Черновик'), ('in_progress', 'В работе'), ('completed', 'Завершен'), ('cancelled', 'Отменен')]

    workspace = models.ForeignKey(Workspace, on_delete=models.CASCADE, related_name='projects', verbose_name="Рабочая область")
    name = models.CharField(max_length=500, verbose_name="Название")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft', verbose_name="Статус")
    start_date = models.DateField(verbose_name="Дата начала")
    end_date = models.DateField(verbose_name="Дата окончания")
    description = models.TextField(blank=True, null=True, verbose_name="Описание")
    customer = models.ForeignKey(Customer, on_delete=models.SET_NULL, blank=True, null=True, related_name='projects', verbose_name="Заказчик")
    technical_task = models.TextField(blank=True, null=True, verbose_name="Техническое задание")
    tax_rate = models.DecimalField(max_digits=5, decimal_places=2, default=6, verbose_name="Налоговая ставка на проект, %", help_text="Налог, который накручивается на итоговую сумму (например, УСН 6%)")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Проект"
        verbose_name_plural = "Проекты"

    def __str__(self):
        return self.nam


#ресурсы проекта
class ProjectResource(models.Model):
    RESOURCE_TYPES = [('staff', 'Сотрудник'), ('contractor', 'Исполнитель'), ('equipment', 'Оборудование') ]

    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='resources', verbose_name="Проект")
    resource_type = models.CharField( max_length=20, choices=RESOURCE_TYPES, verbose_name="Тип ресурса")
    service_id = models.PositiveIntegerField(verbose_name="ID услуги")
    name = models.CharField(max_length=500, verbose_name="Название для документов", help_text="Как этот ресурс будет отображаться в КП и НМА")
    quantity = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Количество единиц")
    start_date = models.DateField(verbose_name="Дата начала")
    end_date = models.DateField(verbose_name="Дата окончания")
    margin_percent = models.DecimalField(max_digits=5, decimal_places=2, default=0, verbose_name="Маржинальность, %")

    class Meta:
        verbose_name = "Ресурс проекта"
        verbose_name_plural = "Ресурсы проекта"

    def __str__(self):
        return f"{self.name} ({self.get_resource_type_display()})"

    def get_cost(self):
        """Себестоимость ресурса"""
        if self.resource_type == 'staff':
            try:
                service = StaffService.objects.get(id=self.service_id)
            except StaffService.DoesNotExist:
                return 0

            price = float(service.get_price())  # цена за единицу

            if service.unit == 'hour':
                # Если услуга в часах, а цена в днях, переводим цену дня в цену часа
                if not service.custom_price:
                    # Авторасчет от оклада: цена дня / 8 = цена часа
                    price = price / 8
                # Если цена указана вручную — считаем, что она уже за час
                return price * float(self.quantity)

            elif service.unit == 'day':
                # Услуга в днях - просто умножаем
                return price * float(self.quantity)

            else:
                # Полная стоимость (fixed)
                return price

        elif self.resource_type == 'contractor':
            try:
                service = ContractorService.objects.get(id=self.service_id)
            except ContractorService.DoesNotExist:
                return 0
            base = float(self.quantity) * float(service.price_per_unit)
            tax = base * (float(service.contractor.tax_rate) / 100)
            return base + tax

        elif self.resource_type == 'equipment':
            try:
                service = EquipmentService.objects.get(id=self.service_id)
            except EquipmentService.DoesNotExist:
                return 0
            return float(self.quantity) * float(service.price_per_unit)

        return 0

    def get_total(self):
        """Итог с маржой"""
        cost = self.get_cost()
        margin = float(self.margin_percent)
        return cost * (1 + margin / 100)

    def get_service_name(self):
        """Название услуги для отображения"""
        try:
            if self.resource_type == 'staff':
                service = StaffService.objects.get(id=self.service_id)
                return f"{service.staff.last_name} — {service.name}"
            elif self.resource_type == 'contractor':
                service = ContractorService.objects.get(id=self.service_id)
                return f"{service.contractor.last_name} — {service.name}"
            elif self.resource_type == 'equipment':
                service = EquipmentService.objects.get(id=self.service_id)
                return f"{service.equipment.name} — {service.name}"
        except:
            return "Услуга не найдена"
        return "—"