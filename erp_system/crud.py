"""Generic in-app CRUD views — professional HTML forms instead of Django admin."""
from django import forms
from django.contrib import messages
from django.db import models as dj_models
from django.shortcuts import get_object_or_404, redirect, render

from apps.products.models import Brand, Category, Product
from apps.customers.models import Customer
from apps.suppliers.models import Supplier
from apps.users.models import Branch, Department, Role
from apps.inventory.models import Warehouse
from apps.employees.models import Employee
from apps.accounting.models import Expense
from apps.purchasing.models import PurchaseOrder
from apps.marketing.models import Campaign, Coupon
from apps.settings.models import CompanySettings, EmailSettings, InvoiceTemplate, ReceiptTemplate, SMSSettings, TaxRate
from apps.ecommerce.models import OnlineStore
from apps.barcode.models import Barcode, LabelTemplate


CRUD_REGISTRY = {
    'product': {
        'model': Product, 'title': 'Product', 'list_url': 'products', 'icon': 'fa-box',
        'fields': ['sku', 'barcode', 'name', 'category', 'brand', 'supplier',
                   'purchase_price', 'selling_price', 'discount_percentage', 'tax_percentage',
                   'material', 'color', 'size', 'weight', 'description', 'image',
                   'stock_quantity', 'minimum_stock_level', 'reorder_quantity',
                   'warranty_months', 'country_of_origin', 'status', 'branch'],
    },
    'category': {
        'model': Category, 'title': 'Category', 'list_url': 'products', 'icon': 'fa-tags',
        'fields': ['name', 'main_category', 'sub_category', 'description', 'image', 'is_active'],
    },
    'brand': {
        'model': Brand, 'title': 'Brand', 'list_url': 'products', 'icon': 'fa-copyright',
        'fields': ['name', 'description', 'website', 'country', 'is_active'],
    },
    'customer': {
        'model': Customer, 'title': 'Customer', 'list_url': 'customers', 'icon': 'fa-users',
        'fields': ['customer_number', 'name', 'email', 'phone', 'alternate_phone',
                   'address', 'city', 'state', 'country', 'postal_code',
                   'date_of_birth', 'gender', 'occupation',
                   'membership_level', 'loyalty_points',
                   'has_credit_account', 'credit_limit', 'branch', 'status',
                   'preferred_contact_method', 'notes'],
    },
    'supplier': {
        'model': Supplier, 'title': 'Supplier', 'list_url': 'suppliers', 'icon': 'fa-truck',
        'fields': ['name', 'code', 'contact_person', 'email', 'phone',
                   'address', 'city', 'country', 'tax_id', 'payment_terms',
                   'credit_limit', 'is_active', 'notes'],
    },
    'employee': {
        'model': Employee, 'title': 'Employee', 'list_url': 'employees', 'icon': 'fa-id-badge',
        'fields': ['user', 'employee_number', 'employment_type', 'status', 'job_title',
                   'department', 'branch', 'basic_salary', 'housing_allowance',
                   'transport_allowance', 'medical_allowance', 'other_allowances',
                   'hire_date', 'probation_end_date', 'contract_end_date',
                   'bank_name', 'bank_account_number', 'bank_routing_number',
                   'emergency_contact_name', 'emergency_contact_phone',
                   'emergency_contact_relationship', 'notes'],
    },
    'role': {
        'model': Role, 'title': 'Role', 'list_url': 'users_page', 'icon': 'fa-user-tag',
        'fields': ['name', 'description'],
    },
    'department': {
        'model': Department, 'title': 'Department', 'list_url': 'employees', 'icon': 'fa-sitemap',
        'fields': ['name', 'description', 'branch'],
    },
    'branch': {
        'model': Branch, 'title': 'Branch', 'list_url': 'branches', 'icon': 'fa-code-branch',
        'fields': ['name', 'code', 'address', 'city', 'country', 'phone', 'email', 'is_active'],
    },
    'warehouse': {
        'model': Warehouse, 'title': 'Warehouse', 'list_url': 'inventory', 'icon': 'fa-warehouse',
        'fields': ['name', 'code', 'branch', 'address', 'manager', 'phone', 'email',
                   'capacity', 'is_active'],
    },
    'expense': {
        'model': Expense, 'title': 'Expense', 'list_url': 'accounting', 'icon': 'fa-receipt',
        'fields': ['category', 'amount', 'description', 'expense_date', 'due_date',
                   'paid_date', 'status', 'account', 'vendor', 'reference', 'branch', 'notes'],
    },
    'purchaseorder': {
        'model': PurchaseOrder, 'title': 'Purchase Order', 'list_url': 'purchasing', 'icon': 'fa-file-invoice',
        'fields': ['supplier', 'branch', 'warehouse', 'expected_delivery_date',
                   'actual_delivery_date', 'discount_amount', 'tax_amount', 'shipping_cost',
                   'total_amount', 'paid_amount', 'status', 'priority',
                   'reference', 'supplier_reference'],
    },
    'coupon': {
        'model': Coupon, 'title': 'Coupon', 'list_url': 'marketing', 'icon': 'fa-ticket',
        'fields': ['code', 'description', 'discount_type', 'discount_value',
                   'minimum_purchase', 'max_discount', 'usage_limit',
                   'valid_from', 'valid_until', 'is_active'],
    },
    'campaign': {
        'model': Campaign, 'title': 'Campaign', 'list_url': 'marketing', 'icon': 'fa-bullhorn',
        'fields': ['name', 'campaign_type', 'description', 'start_date', 'end_date',
                   'status', 'budget', 'branch'],
    },
    'taxrate': {
        'model': TaxRate, 'title': 'Tax Rate', 'list_url': 'settings', 'icon': 'fa-percent',
        'fields': ['name', 'rate', 'is_default', 'is_active', 'applies_to'],
    },
    'invoicetemplate': {
        'model': InvoiceTemplate, 'title': 'Invoice Template', 'list_url': 'settings', 'icon': 'fa-file-invoice-dollar',
        'fields': ['name', 'is_default', 'header_text', 'footer_text',
                   'terms_and_conditions', 'show_company_details', 'show_customer_details',
                   'show_tax_details', 'show_barcode'],
    },
    'receipttemplate': {
        'model': ReceiptTemplate, 'title': 'Receipt Template', 'list_url': 'settings', 'icon': 'fa-receipt',
        'fields': ['name', 'is_default', 'paper_width', 'show_logo', 'show_customer',
                   'show_tax', 'show_barcode', 'footer_text'],
    },
    'onlinestore': {
        'model': OnlineStore, 'title': 'Online Store', 'list_url': 'ecommerce', 'icon': 'fa-globe',
        'fields': ['name', 'platform', 'store_url', 'api_key', 'api_secret', 'is_active',
                   'auto_sync', 'sync_interval_minutes', 'sync_products', 'sync_inventory',
                   'sync_orders', 'sync_customers', 'notes'],
    },
    'labeltemplate': {
        'model': LabelTemplate, 'title': 'Label Template', 'list_url': 'barcode', 'icon': 'fa-barcode',
        'fields': ['name', 'width', 'height', 'is_default'],
    },
    'barcode': {
        'model': Barcode, 'title': 'Barcode', 'list_url': 'barcode', 'icon': 'fa-barcode',
        'fields': ['product', 'barcode_type', 'barcode_value', 'is_primary'],
    },
    'companysettings': {
        'model': CompanySettings, 'title': 'Company Settings', 'list_url': 'settings', 'icon': 'fa-building',
        'fields': ['company_name', 'tagline', 'logo', 'email', 'phone', 'address', 'city',
                   'country', 'website', 'currency', 'currency_symbol', 'language',
                   'timezone', 'date_format', 'invoice_prefix', 'receipt_prefix',
                   'receipt_footer', 'tax_inclusive_pricing', 'low_stock_alert_threshold',
                   'session_timeout_minutes', 'enable_two_factor_auth', 'enable_offline_mode'],
    },
    'emailsettings': {
        'model': EmailSettings, 'title': 'Email Settings', 'list_url': 'settings', 'icon': 'fa-envelope',
        'fields': ['enabled', 'smtp_host', 'smtp_port', 'use_tls', 'username', 'password',
                   'from_email', 'from_name'],
    },
    'smssettings': {
        'model': SMSSettings, 'title': 'SMS Settings', 'list_url': 'settings', 'icon': 'fa-sms',
        'fields': ['enabled', 'provider', 'api_key', 'api_secret', 'sender_id', 'gateway_url'],
    },
}

# auto-number fields: blank allowed on create (model save() generates them)
AUTO_NUMBER_FIELDS = {'customer_number', 'employee_number', 'expense_number',
                      'order_number', 'entry_number', 'receipt_number'}

# Textarea-ish fields get a wider grid cell
WIDE_FIELDS = {'description', 'notes', 'address', 'header_text', 'footer_text',
               'terms_and_conditions', 'termination_reason', 'rejection_reason'}


def _make_form(model, fields, data=None, files=None, instance=None):
    Form = forms.modelform_factory(model, fields=fields)
    form = Form(data, files, instance=instance)
    model_fields = {f.name: f for f in model._meta.fields}
    for name, field in form.fields.items():
        mf = model_fields.get(name)
        # pre-fill model defaults so required-with-default fields submit cleanly
        if mf is not None and mf.has_default() and not field.initial:
            default = mf.default() if callable(mf.default) else mf.default
            field.initial = default
        widget = field.widget
        if isinstance(field, (forms.DateField, forms.DateTimeField, forms.TimeField)) and not isinstance(field, forms.ModelChoiceField):
            if isinstance(field, forms.DateTimeField):
                widget = forms.DateTimeInput(format='%Y-%m-%dT%H:%M', attrs={'type': 'datetime-local'})
            elif isinstance(field, forms.DateField):
                widget = forms.DateInput(format='%Y-%m-%d', attrs={'type': 'date'})
            else:
                widget = forms.TimeInput(format='%H:%M', attrs={'type': 'time'})
            field.widget = widget
        if isinstance(field.widget, forms.CheckboxInput):
            field.widget.attrs['class'] = 'form-check-input'
        elif isinstance(field.widget, (forms.Select, forms.SelectMultiple)):
            field.widget.attrs['class'] = 'form-select'
        elif isinstance(field.widget, forms.Textarea):
            field.widget.attrs.update({'class': 'form-control', 'rows': 3})
        elif isinstance(field.widget, forms.ClearableFileInput):
            field.widget.attrs['class'] = 'form-control'
        elif isinstance(field.widget, forms.NumberInput):
            field.widget.attrs.update({'class': 'form-control', 'step': 'any'})
        else:
            field.widget.attrs.setdefault('class', 'form-control')
        if name in AUTO_NUMBER_FIELDS and instance is None:
            field.required = False
            field.help_text = 'Leave blank to auto-generate.'
    return form


def crud_form(request, slug, pk=None):
    cfg = CRUD_REGISTRY.get(slug)
    if not cfg:
        messages.error(request, 'Unknown record type.')
        return redirect('dashboard')

    from .views import _is_owner
    is_owner = _is_owner(request.user)

    # system-level records are owner-only
    OWNER_ONLY = {'taxrate', 'invoicetemplate', 'receipttemplate',
                  'companysettings', 'emailsettings', 'smssettings', 'role'}
    if slug in OWNER_ONLY and not is_owner:
        messages.error(request, 'Only owners can manage this.')
        return redirect('dashboard')

    model, title = cfg['model'], cfg['title']
    instance = get_object_or_404(model.objects.all(), pk=pk) if pk else None

    # branch managers can only touch records in their own branch
    has_branch_field = any(f.name == 'branch' for f in model._meta.fields)
    if not is_owner and has_branch_field:
        if instance is not None and getattr(instance, 'branch_id', None) != request.user.branch_id:
            messages.error(request, 'That record belongs to another branch.')
            return redirect(cfg['list_url'])

    if request.method == 'POST':
        if request.POST.get('action') == 'delete' and instance is not None:
            label = str(instance)
            try:
                instance.delete()
                messages.success(request, f'{title} "{label}" deleted.')
            except (dj_models.ProtectedError, dj_models.RestrictedError):
                messages.error(request, f'Cannot delete this {title.lower()}: it is referenced by other records.')
            return redirect(cfg['list_url'])

        # pre-fill empty values for fields that have model defaults
        post = request.POST.copy()
        model_fields = {f.name: f for f in model._meta.fields}
        for name, mf in model_fields.items():
            if (name in cfg['fields'] and mf.has_default()
                    and not isinstance(mf, dj_models.BooleanField)
                    and not post.get(name)):
                default = mf.default() if callable(mf.default) else mf.default
                post[name] = '' if default is None else str(default)

        form = _make_form(model, cfg['fields'], post, request.FILES, instance)
        if not is_owner and 'branch' in form.fields:
            form.fields['branch'].queryset = form.fields['branch'].queryset.filter(pk=request.user.branch_id)
            form.fields['branch'].initial = request.user.branch_id
        if form.is_valid():
            obj = form.save(commit=False)
            if not is_owner and has_branch_field:
                obj.branch_id = request.user.branch_id
            obj.save()
            messages.success(request, f'{title} "{obj}" saved successfully.')
            return redirect(cfg['list_url'])
        messages.error(request, 'Please fix the errors below and try again.')
    else:
        form = _make_form(model, cfg['fields'], instance=instance)
        if not is_owner and 'branch' in form.fields:
            form.fields['branch'].queryset = form.fields['branch'].queryset.filter(pk=request.user.branch_id)
            form.fields['branch'].initial = request.user.branch_id

    # annotate fields for template layout
    for name, field in form.fields.items():
        field.is_wide = name in WIDE_FIELDS or isinstance(field.widget, forms.Textarea)
        field.is_checkbox = isinstance(field.widget, forms.CheckboxInput)

    return render(request, 'crud_form.html', {
        'form': form,
        'title': f"{'Edit' if instance else 'Add'} {title}",
        'subtitle': str(instance) if instance else f'Create a new {title.lower()}',
        'instance': instance,
        'slug': slug,
        'pk': pk,
        'list_url': cfg['list_url'],
        'icon': cfg.get('icon', 'fa-edit'),
    })
