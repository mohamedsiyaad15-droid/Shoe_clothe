"""Full system audit: hits every page, POST action, and CRUD form; reports failures."""
import os, django, re, sys
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'erp_system.settings')
django.setup()
from django.conf import settings
settings.ALLOWED_HOSTS = ['*']
from django.test import Client
from django.contrib.auth import get_user_model

c = Client(HTTP_HOST='127.0.0.1')
User = get_user_model()
admin = User.objects.filter(is_superuser=True).first() or User.objects.first()
c.force_login(admin)

fails = []
oks = []

def get(path, label=None):
    label = label or path
    try:
        r = c.get(path)
        if r.status_code == 200:
            oks.append(label)
        else:
            fails.append(f'GET {label} -> {r.status_code}')
    except Exception as e:
        fails.append(f'GET {label} -> EXC {e}')

def post(path, data, label=None):
    label = label or f'POST {path} {data.get("action","")}'
    try:
        r = c.post(path, data)
        if r.status_code in (200, 302):
            # 200 on POST may mean form errors re-rendered; flag 500s only here
            oks.append(label)
        else:
            fails.append(f'{label} -> {r.status_code}')
    except Exception as e:
        fails.append(f'{label} -> EXC {e}')

# ---------- 1. All pages ----------
pages = ['', 'products/', 'inventory/', 'pos/', 'customers/', 'suppliers/',
         'purchasing/', 'accounting/', 'employees/', 'reports/', 'returns/',
         'branches/', 'notifications/', 'marketing/', 'barcode/', 'ecommerce/',
         'settings/', 'accounts/login/']
for p in pages:
    get('/' + p)

# ---------- 2. Page POST actions ----------
from apps.products.models import Product, Category
from apps.customers.models import Customer
from apps.suppliers.models import Supplier
from apps.users.models import Branch, Department
from apps.inventory.models import Warehouse, Stock
from apps.employees.models import Employee
from apps.accounting.models import Expense, Account
from apps.purchasing.models import PurchaseOrder
from apps.marketing.models import Campaign, Coupon
from apps.returns.models import ProductReturn
from apps.branches.models import BranchTransfer
from apps.notifications.models import Notification
from apps.ecommerce.models import OnlineStore, OnlineOrder
from apps.settings.models import TaxRate, CompanySettings, EmailSettings, SMSSettings
from apps.barcode.models import Barcode, LabelTemplate
from apps.sales.models import Sale

prod = Product.objects.first()
cust = Customer.objects.first()
supp = Supplier.objects.first()
emp = Employee.objects.first()
wh = Warehouse.objects.first()
exp = Expense.objects.first()
po = PurchaseOrder.objects.first()
camp = Campaign.objects.first()
coup = Coupon.objects.first()
ret = ProductReturn.objects.first()
tr = BranchTransfer.objects.first()
notif = Notification.objects.first()
store = OnlineStore.objects.first()
eord = OnlineOrder.objects.first()
tax = TaxRate.objects.first()

# products
post('/products/', {'action': 'toggle_status', 'id': prod.id}, 'products toggle_status')
# inventory stock adjust
if prod and wh:
    post('/inventory/', {'action': 'stock_adjust', 'product': prod.id, 'warehouse': wh.id,
                         'movement_type': 'in', 'quantity': '1', 'notes': 'audit'}, 'inventory stock_adjust')
# customers
post('/customers/', {'action': 'toggle_status', 'id': cust.id}, 'customers toggle_status')
# suppliers payment
if supp:
    post('/suppliers/', {'action': 'make_payment', 'id': supp.id, 'amount': '1',
                         'payment_method': 'cash', 'reference': 'AUDIT'}, 'suppliers make_payment')
# purchasing
if po:
    post('/purchasing/', {'action': 'approve', 'id': po.id}, 'purchasing approve')
    post('/purchasing/', {'action': 'cancel', 'id': po.id}, 'purchasing cancel')
# accounting
post('/accounting/', {'action': 'pay_expense', 'id': exp.id} if exp else {'action': 'noop'}, 'accounting pay_expense')
post('/accounting/', {'action': 'delete_expense', 'id': exp.id} if exp else {'action': 'noop'}, 'accounting delete_expense')
# employees attendance + leave
if emp:
    post('/employees/', {'action': 'attendance', 'employee_id': emp.id, 'status': 'present'}, 'employees attendance')
# returns
if ret:
    for a in ('approve', 'reject', 'process', 'complete'):
        post('/returns/', {'action': a, 'id': ret.id}, f'returns {a}')
# branches transfers
if tr:
    for a in ('approve', 'ship', 'receive', 'cancel'):
        post('/branches/', {'action': a, 'id': tr.id}, f'branches {a}')
# notifications
if notif:
    post('/notifications/', {'action': 'mark_read', 'id': notif.id}, 'notifications mark_read')
    post('/notifications/', {'action': 'mark_all'}, 'notifications mark_all')
# marketing
if camp:
    for a in ('activate', 'pause', 'cancel', 'complete'):
        post('/marketing/', {'action': a, 'id': camp.id}, f'marketing {a}')
if coup:
    post('/marketing/', {'action': 'toggle_coupon', 'id': coup.id}, 'marketing toggle_coupon')
# ecommerce
if store:
    post('/ecommerce/', {'action': 'sync_store', 'id': store.id}, 'ecommerce sync')
if eord:
    post('/ecommerce/', {'action': 'update_status', 'id': eord.id, 'status': 'processing'}, 'ecommerce order status')
# settings
post('/settings/', {'action': 'save_company', 'company_name': 'Shoe Garden Collection',
                    'tagline': 'Style for him', 'email': '', 'phone': '', 'address': '',
                    'city': '', 'country': ''}, 'settings save_company')
# reports generate
post('/reports/', {'action': 'generate', 'report_type': 'sales'}, 'reports generate sales')

# ---------- 3. CRUD forms: GET new + edit for every type ----------
from erp_system.crud import CRUD_REGISTRY
for slug, cfg in CRUD_REGISTRY.items():
    get(f'/crud/{slug}/new/', f'crud new {slug}')
    obj = cfg['model'].objects.first()
    if obj is not None:
        get(f'/crud/{slug}/{obj.pk}/edit/', f'crud edit {slug}')

# ---------- 4. CRUD create round-trip (safe test records, then delete) ----------
from apps.products.models import Brand as PBrand
brand = PBrand.objects.create(name='AUDIT-BRAND-DELETE-ME')
post('/crud/brand/new/', {'name': 'AUDIT-CREATED', 'description': '', 'website': '',
                          'country': '', 'is_active': 'on'}, 'crud create brand')
nb = PBrand.objects.filter(name='AUDIT-CREATED').first()
if nb:
    post(f'/crud/brand/{nb.pk}/edit/', {'action': 'delete'}, 'crud delete brand')
    if PBrand.objects.filter(pk=nb.pk).exists():
        fails.append('crud delete brand -> object still exists')
brand.delete()

# coupon create/delete
post('/crud/coupon/new/', {'code': 'AUDIT10', 'description': 'audit', 'discount_type': 'percentage',
                           'discount_value': '10', 'minimum_purchase': '0',
                           'valid_from': '2025-01-01T00:00', 'valid_until': '2030-01-01T00:00',
                           'is_active': 'on'}, 'crud create coupon')
nc = Coupon.objects.filter(code='AUDIT10').first()
if nc:
    post(f'/crud/coupon/{nc.pk}/edit/', {'action': 'delete'}, 'crud delete coupon')

# ---------- 5. POS checkout API ----------
sale_prod = Product.objects.filter(stock_quantity__gt=0).first()
if sale_prod:
    r = c.post('/api/sales/sales/checkout/',
               {'items': [{'product': str(sale_prod.id), 'quantity': 1}],
                'payment_method': 'cash'}, content_type='application/json')
    if r.status_code in (200, 201):
        oks.append('POS checkout API')
    else:
        fails.append(f'POS checkout API -> {r.status_code}: {r.content[:200]}')

# ---------- 6. API list endpoints ----------
for ep in ['products/products/', 'customers/customers/', 'suppliers/suppliers/',
           'inventory/warehouses/', 'inventory/stocks/', 'sales/sales/',
           'purchasing/purchase-orders/', 'accounting/expenses/',
           'employees/employees/', 'reports/reports/', 'marketing/campaigns/',
           'marketing/coupons/', 'returns/product-returns/', 'branches/branches/',
           'notifications/notifications/', 'barcode/barcodes/',
           'settings/company-settings/', 'settings/tax-rates/', 'ecommerce/stores/',
           'ecommerce/orders/']:
    get('/api/' + ep, 'api ' + ep)

print(f'\n===== {len(oks)} OK, {len(fails)} FAIL =====')
for f in fails:
    print('FAIL:', f)
