from django import forms
from .models import Customer, Staff, StaffService, Contractor, ContractorService, Equipment, EquipmentService, Project


class CustomerForm(forms.ModelForm):
    class Meta:
        model = Customer
        fields = [
            'customer_type',
            'inn',
            'company_name',
            'director_full_name',
            'full_name',
            'email',
            'phone',
        ]
        widgets = {
            'customer_type': forms.Select(attrs={
                'class': 'form-select',
                'id': 'id_customer_type',
                'onchange': 'toggleCustomerFields()',
            }),
            'inn': forms.TextInput(attrs={'class': 'form-control'}),
            'company_name': forms.TextInput(attrs={
                'class': 'form-control',
                'id': 'id_company_name',
            }),
            'director_full_name': forms.TextInput(attrs={
                'class': 'form-control',
                'id': 'id_director_full_name',
            }),
            'full_name': forms.TextInput(attrs={
                'class': 'form-control',
                'id': 'id_full_name',
            }),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'phone': forms.TextInput(attrs={'class': 'form-control'}),
        }

class StaffForm(forms.ModelForm):
    class Meta:
        model = Staff
        fields = ['last_name', 'first_name', 'middle_name', 'position', 'monthly_salary', 'tax_rate']
        widgets = {
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'middle_name': forms.TextInput(attrs={'class': 'form-control'}),
            'position': forms.TextInput(attrs={'class': 'form-control'}),
            'monthly_salary': forms.NumberInput(attrs={'class': 'form-control'}),
            'tax_rate': forms.NumberInput(attrs={'class': 'form-control'}),
        }
class ContractorForm(forms.ModelForm):
    class Meta:
        model = Contractor
        fields = ['last_name', 'first_name', 'middle_name', 'contractor_type', 'tax_rate']
        widgets = {
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'middle_name': forms.TextInput(attrs={'class': 'form-control'}),
            'contractor_type': forms.Select(attrs={
                'class': 'form-select',
                'id': 'id_contractor_type',
                'onchange': 'toggleTaxRate()',
            }),
            'tax_rate': forms.NumberInput(attrs={
                'class': 'form-control',
                'id': 'id_tax_rate',
            }),
        }

class EquipmentForm(forms.ModelForm):
    class Meta:
        model = Equipment
        fields = ['name', 'description', 'equipment_type', 'min_rent_cost']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'equipment_type': forms.Select(attrs={
                'class': 'form-select',
                'id': 'id_equipment_type',
                'onchange': 'toggleRentCost()',
            }),
            'min_rent_cost': forms.NumberInput(attrs={
                'class': 'form-control',
                'id': 'id_min_rent_cost',
            }),
        }


class ProjectForm(forms.ModelForm):
    class Meta:
        model = Project
        fields = ['name', 'start_date', 'end_date', 'description', 'customer', 'technical_task', 'tax_rate']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'start_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'end_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'customer': forms.Select(attrs={'class': 'form-select'}),
            'technical_task': forms.Textarea(attrs={'class': 'form-control', 'rows': 6}),
            'tax_rate': forms.NumberInput(attrs={'class': 'form-control'}),
        }