"""
Seed sample data for Shoe Garden Collection ERP.
Run:  python manage.py shell < seed_data.py
"""
import random
from datetime import date, timedelta
from decimal import Decimal

from django.db import models
from django.utils import timezone

from apps.users.models import User, Branch, Department, Role
from apps.products.models import Category, Brand, Supplier, Product
from apps.inventory.models import Warehouse, WarehouseLocation, Stock, StockMovement
from apps.customers.models import Customer
from apps.employees.models import Employee, Attendance
from apps.sales.models import Sale, SaleItem, Payment
from apps.purchasing.models import PurchaseOrder, PurchaseOrderItem
from apps.accounting.models import Account, Expense
from apps.marketing.models import Campaign, Coupon, LoyaltyReward
from apps.ecommerce.models import OnlineStore, OnlineOrder, OnlineOrderItem
from apps.notifications.models import Notification
from apps.settings.models import TaxRate

random.seed(42)
today = date.today()


def pick(seq):
    return random.choice(seq)


# ---------------------------------------------------------------- branches
branches = []
for name, code, city in [
    ('Main Branch', 'HQ', 'Karachi'),
    ('North Branch', 'NTH', 'Lahore'),
    ('South Branch', 'STH', 'Islamabad'),
]:
    b, _ = Branch.objects.get_or_create(code=code, defaults={
        'name': name, 'address': f'{code} Street, Main Market', 'city': city,
        'country': 'Pakistan', 'phone': '+92 300 1234567', 'email': f'{code.lower()}@shoegarden.com',
    })
    branches.append(b)
main = branches[0]

# ---------------------------------------------------------------- categories
for main_cat, subs in Category.SUB_CATEGORIES.items():
    for sub in subs:
        Category.objects.get_or_create(
            main_category=main_cat, sub_category=sub,
            defaults={'name': sub},
        )

# ---------------------------------------------------------------- brands & suppliers
brands = []
for bn in ['Nike', 'Adidas', 'Puma', 'Converse', 'Shoe Garden', 'Locomotive', 'Metro', 'Agha Noor']:
    b, _ = Brand.objects.get_or_create(name=bn)
    brands.append(b)

suppliers = []
for s in [
    dict(name='Shoe Masters Distributors', code='SUP-001'),
    dict(name='Urban Footwear Co.', code='SUP-002'),
    dict(name='Fashion Line Traders', code='SUP-003'),
    dict(name='Apex Garments Ltd.', code='SUP-004'),
]:
    sp, _ = Supplier.objects.get_or_create(code=s['code'], defaults={
        **s, 'contact_person': 'Ali Raza', 'email': f"{s['code'].lower()}@supplier.com",
        'phone': '+92 321 0000000', 'address': 'Industrial Area', 'city': 'Karachi',
        'country': 'Pakistan', 'payment_terms': 'Net 30', 'credit_limit': Decimal('500000'),
    })
    suppliers.append(sp)

# ---------------------------------------------------------------- products
PRODUCTS = [
    ('Air Max Runner Sneakers', 'shoes', 'Sneakers', 0, 4500, 7999, '42', 'Black/White'),
    ('Court Classic Sneakers', 'shoes', 'Sneakers', 1, 3800, 6499, '41', 'White'),
    ('Urban Slip-On Sneakers', 'shoes', 'Sneakers', 2, 3200, 5499, '43', 'Grey'),
    ('Oxford Formal Shoes', 'shoes', 'Formal Shoes', 3, 5500, 9999, '42', 'Black'),
    ('Derby Dress Shoes', 'shoes', 'Formal Shoes', 3, 6000, 10999, '43', 'Brown'),
    ('Chelsea Boots', 'shoes', 'Boots', 2, 7000, 12999, '42', 'Black'),
    ('Hiker Leather Boots', 'shoes', 'Boots', 4, 6500, 11999, '44', 'Brown'),
    ('Beach Sandals', 'shoes', 'Sandals', 5, 1800, 3499, '42', 'Brown'),
    ('Sports Running Sandals', 'shoes', 'Sandals', 0, 2500, 4499, '41', 'Blue'),
    ('Penny Loafers', 'shoes', 'Loafers', 1, 4800, 8499, '42', 'Black'),
    ('Driving Loafers', 'shoes', 'Loafers', 4, 4200, 7499, '43', 'Tan'),
    ('Pro Training Shoes', 'shoes', 'Sports Shoes', 0, 5200, 8999, '42', 'Red'),
    ('Cricket Spikes', 'shoes', 'Sports Shoes', 6, 4000, 6999, '44', 'White'),
    ('Classic Cotton T-Shirt', 'clothing', 'T-Shirts', 4, 500, 1199, 'L', 'White'),
    ('Polo T-Shirt', 'clothing', 'Polo Shirts', 5, 700, 1499, 'M', 'Navy'),
    ('Striped Shirt', 'clothing', 'Shirts', 6, 900, 1899, 'L', 'Blue/White'),
    ('Fleece Hoodie', 'clothing', 'Hoodies', 2, 1500, 2999, 'L', 'Black'),
    ('Denim Jacket', 'clothing', 'Jackets', 4, 2200, 4199, 'M', 'Blue'),
    ('Slim Fit Jeans', 'clothing', 'Jeans', 7, 1800, 3499, '32', 'Dark Blue'),
    ('Chino Trousers', 'clothing', 'Trousers', 6, 1200, 2499, '32', 'Beige'),
    ('Cargo Shorts', 'clothing', 'Shorts', 5, 900, 1799, '32', 'Olive'),
    ('Two-Piece Suit', 'clothing', 'Suits', 4, 8000, 14999, '42R', 'Charcoal'),
    ('Leather Belt', 'accessories', 'Belts', 4, 400, 999, 'One Size', 'Brown'),
    ('Canvas Wallet', 'accessories', 'Wallets', 5, 300, 799, 'One Size', 'Black'),
    ('Snapback Cap', 'accessories', 'Caps', 6, 250, 599, 'One Size', 'Black'),
    ('Crew Socks (3-pack)', 'accessories', 'Socks', 4, 200, 499, 'One Size', 'White'),
    ('Chronograph Watch', 'accessories', 'Watches', 7, 5000, 8999, 'One Size', 'Silver'),
    ('Aviator Sunglasses', 'accessories', 'Sunglasses', 5, 600, 1499, 'One Size', 'Gold'),
    ('Travel Duffel Bag', 'accessories', 'Bags', 6, 1500, 2999, 'One Size', 'Grey'),
    ('Oud Perfume 100ml', 'accessories', 'Perfumes', 4, 2500, 4999, '100ml', 'Amber'),
]

products = []
for i, (name, mcat, scat, bi, cost, price, size, color) in enumerate(PRODUCTS):
    p, _ = Product.objects.update_or_create(
        sku=f'SGC-{1001 + i}',
        defaults={
            'name': name,
            'category': Category.objects.get(main_category=mcat, sub_category=scat),
            'brand': brands[bi],
            'supplier': suppliers[i % len(suppliers)],
            'purchase_price': Decimal(cost),
            'selling_price': Decimal(price),
            'discount_percentage': Decimal(random.choice([0, 0, 0, 5, 10])),
            'tax_percentage': Decimal('0'),
            'material': pick(['Leather', 'Canvas', 'Cotton', 'Synthetic', 'Suede']),
            'color': color,
            'size': size,
            'barcode': f'890{1000 + i:010d}'[:13],
            'stock_quantity': random.randint(5, 60),
            'minimum_stock_level': random.choice([5, 10, 15]),
            'reorder_quantity': 20,
            'branch': main,
            'description': f'{name} — quality {scat.lower()} from {brands[bi].name}.',
            'status': 'active',
        },
    )
    products.append(p)

# ---------------------------------------------------------------- warehouses & stock
warehouses = []
for i, b in enumerate(branches):
    w, _ = Warehouse.objects.get_or_create(code=f'WH-{b.code}', defaults={
        'name': f'{b.name} Warehouse', 'branch': b, 'address': b.address,
        'capacity': 5000, 'phone': b.phone, 'email': b.email,
    })
    warehouses.append(w)
    for zone in ['A', 'B', 'C']:
        WarehouseLocation.objects.get_or_create(
            warehouse=w, zone=zone, aisle='1', shelf='1',
            defaults={'description': f'Zone {zone}'},
        )

for p in products:
    for w in warehouses[:2]:
        qty = random.randint(0, 40)
        Stock.objects.update_or_create(
            product=p, warehouse=w, batch_number='',
            defaults={'quantity': qty, 'cost_per_unit': p.purchase_price},
        )
        if not StockMovement.objects.filter(product=p, warehouse=w, reference='SEED').exists():
            StockMovement.objects.create(
                movement_type='in', product=p, warehouse=w, quantity=qty,
                reference='SEED', notes='Initial stock',
            )

# ---------------------------------------------------------------- users & staff
Role.objects.get_or_create(name='Super Admin')
for rname in ['Branch Manager', 'Accountant', 'Cashier', 'Salesperson',
              'Inventory Officer', 'Storekeeper', 'Purchasing Officer', 'HR Officer']:
    Role.objects.get_or_create(name=rname)

staff = [
    ('manager', 'branch_manager', 'Fatima', 'Khan'),
    ('cashier1', 'cashier', 'Usman', 'Ali'),
    ('cashier2', 'cashier', 'Ayesha', 'Malik'),
    ('sales1', 'salesperson', 'Bilal', 'Ahmed'),
    ('inv1', 'inventory_officer', 'Sara', 'Tariq'),
    ('accountant1', 'accountant', 'Hamza', 'Sheikh'),
]
admin = User.objects.get(username='admin')
users = [admin]
for uname, role, fname, lname in staff:
    u, _ = User.objects.get_or_create(username=uname, defaults={
        'first_name': fname, 'last_name': lname,
        'email': f'{uname}@shoegarden.com', 'role': role,
        'branch': main, 'is_active': True,
    })
    u.set_password('password123')
    u.save()
    users.append(u)

departments = []
for dname in ['Sales', 'Inventory', 'Accounts', 'HR']:
    d, _ = Department.objects.get_or_create(name=dname, branch=main)
    departments.append(d)

for i, u in enumerate(users[1:], start=1):
    emp, _ = Employee.objects.get_or_create(
        user=u,
        defaults={
            'employee_number': f'EMP{i:04d}',
            'job_title': u.get_role_display(),
            'department': departments[i % len(departments)],
            'branch': main,
            'basic_salary': Decimal(random.choice([40000, 55000, 70000])),
            'housing_allowance': Decimal('10000'),
            'transport_allowance': Decimal('5000'),
            'total_salary': Decimal(random.choice([55000, 70000, 85000])),
            'hire_date': today - timedelta(days=random.randint(90, 900)),
        },
    )
    Attendance.objects.get_or_create(
        employee=emp, date=today - timedelta(days=1),
        defaults={'status': 'present', 'work_hours': Decimal('8.0')},
    )

# ---------------------------------------------------------------- customers
first = ['Ahmed', 'Bilal', 'Tariq', 'Hassan', 'Omar', 'Zain', 'Hamza', 'Ali', 'Saad', 'Fahad',
         'Kamran', 'Nabeel', 'Rashid', 'Shoaib', 'Waqas']
last = ['Khan', 'Malik', 'Raza', 'Ahmed', 'Hussain', 'Iqbal', 'Mehmood', 'Siddiqui', 'Tariq', 'Yousaf']
levels = ['bronze', 'silver', 'gold', 'platinum']
customers = []
for i in range(15):
    c, _ = Customer.objects.get_or_create(
        email=f'customer{i+1}@example.com',
        defaults={
            'name': f'{pick(first)} {pick(last)}',
            'phone': f'+92 300 {random.randint(1000000, 9999999)}',
            'city': pick(['Karachi', 'Lahore', 'Islamabad', 'Rawalpindi', 'Faisalabad']),
            'country': 'Pakistan',
            'membership_level': pick(levels),
            'loyalty_points': random.randint(0, 2000),
            'branch': main,
        },
    )
    customers.append(c)

# ---------------------------------------------------------------- sales (past 14 days)
Sale.objects.all().delete()  # dev seed: avoid duplicates on re-run
payment_methods = ['cash', 'card', 'mobile', 'credit']
for d in range(14):
    day = today - timedelta(days=d)
    for _ in range(random.randint(2, 5)):
        cust = pick(customers + [None])
        cashier = pick(users[2:4])
        items = random.sample(products, random.randint(1, 4))
        sale = Sale.objects.create(
            branch=pick(branches),
            customer=cust,
            cashier=cashier,
            payment_method=pick(payment_methods),
            subtotal=Decimal('0'),
            total_amount=Decimal('0'),
            paid_amount=Decimal('0'),
        )
        subtotal = Decimal('0')
        for p in items:
            qty = random.randint(1, 3)
            unit = p.discounted_price
            disc = (unit * qty * p.discount_percentage / 100).quantize(Decimal('0.01'))
            line_sub = unit * qty
            line_total = line_sub - disc
            SaleItem.objects.create(
                sale=sale, product=p, quantity=qty, unit_price=unit,
                discount_percentage=p.discount_percentage, discount_amount=disc,
                tax_percentage=p.tax_percentage, tax_amount=Decimal('0'),
                subtotal=line_sub, total=line_total,
            )
            subtotal += line_sub
            st = Stock.objects.filter(product=p, warehouse=warehouses[0]).first()
            if st and st.quantity >= qty:
                st.quantity -= qty
                st.save(update_fields=['quantity'])
        agg = sale.items.aggregate(
            s=models.Sum('discount_amount'), t=models.Sum('total'), tx=models.Sum('tax_amount')
        )
        sale.subtotal = subtotal
        sale.discount_amount = agg['s'] or Decimal('0')
        sale.tax_amount = agg['tx'] or Decimal('0')
        sale.total_amount = agg['t'] or Decimal('0')
        sale.paid_amount = sale.total_amount
        sale.save()
        Payment.objects.create(
            sale=sale, payment_type='full', amount=sale.total_amount,
            payment_method=sale.payment_method, processed_by=cashier,
        )
        if cust:
            cust.total_purchases += sale.total_amount
            cust.loyalty_points += int(sale.total_amount / 100)
            cust.save(update_fields=['total_purchases', 'loyalty_points'])
        # backdate created_at (auto_now_add ignores manual values)
        ts = timezone.make_aware(
            timezone.datetime.combine(day, timezone.datetime.min.time())
        ) + timedelta(hours=random.randint(10, 21), minutes=random.randint(0, 59))
        Sale.objects.filter(pk=sale.pk).update(created_at=ts)

# ---------------------------------------------------------------- purchasing
PurchaseOrder.objects.all().delete()  # dev seed: avoid duplicates on re-run
for i, sp in enumerate(suppliers[:2]):
    po = PurchaseOrder.objects.create(
        supplier=sp, branch=main, warehouse=warehouses[0],
        expected_delivery_date=today + timedelta(days=7),
        status='received' if i == 0 else 'approved',
        priority='medium', created_by=admin,
        approved_by=admin if i == 0 else None,
        subtotal=Decimal('0'), total_amount=Decimal('0'),
    )
    for p in random.sample(products, 5):
        qty = random.randint(10, 30)
        PurchaseOrderItem.objects.create(
            purchase_order=po, product=p, quantity=qty,
            unit_cost=p.purchase_price, subtotal=p.purchase_price * qty,
            total=p.purchase_price * qty,
        )
    agg = po.items.aggregate(t=models.Sum('total'))
    po.subtotal = agg['t'] or Decimal('0')
    po.total_amount = po.subtotal
    po.paid_amount = po.subtotal if i == 0 else Decimal('0')
    po.save()

# ---------------------------------------------------------------- expenses & accounts
acct_exp, _ = Account.objects.get_or_create(
    code='5000', defaults={'name': 'Operating Expenses', 'account_type': 'expense',
                           'sub_type': 'operating_expense'}
)
acct_cash, _ = Account.objects.get_or_create(
    code='1000', defaults={'name': 'Cash', 'account_type': 'asset', 'sub_type': 'current_asset'}
)
for i, (cat, amt) in enumerate([
    ('rent', 150000), ('utilities', 25000), ('salaries', 220000),
    ('supplies', 15000), ('marketing', 30000), ('maintenance', 12000),
    ('travel', 8000), ('insurance', 20000),
]):
    Expense.objects.get_or_create(
        expense_number=f'EXP-{today.year}{i+1:04d}',
        defaults={
            'category': cat, 'amount': Decimal(amt),
            'expense_date': today - timedelta(days=random.randint(1, 30)),
            'status': 'paid', 'paid_date': today - timedelta(days=random.randint(0, 5)),
            'account': acct_exp, 'vendor': 'Various', 'branch': main,
            'created_by': admin, 'approved_by': admin,
        },
    )

# ---------------------------------------------------------------- marketing
Campaign.objects.get_or_create(name='Eid Sale 2026', defaults={
    'campaign_type': 'seasonal', 'description': 'Special Eid collection discounts',
    'start_date': today - timedelta(days=5), 'end_date': today + timedelta(days=15),
    'status': 'active', 'budget': Decimal('100000'), 'branch': main, 'created_by': admin,
})
Campaign.objects.get_or_create(name='Winter Clearance', defaults={
    'campaign_type': 'discount', 'description': 'Clearance on winter stock',
    'start_date': today - timedelta(days=20), 'end_date': today - timedelta(days=2),
    'status': 'completed', 'budget': Decimal('50000'), 'branch': main, 'created_by': admin,
})
Coupon.objects.get_or_create(code='SAVE10', defaults={
    'description': '10% off on orders above 5000', 'discount_type': 'percentage',
    'discount_value': Decimal('10'), 'minimum_purchase': Decimal('5000'),
    'usage_limit': 100, 'used_count': 23,
    'valid_from': timezone.now() - timedelta(days=10),
    'valid_until': timezone.now() + timedelta(days=20),
    'is_active': True,
})
for rn, pts in [('Bronze Member', 500), ('Silver Member', 1000), ('Gold VIP', 2500)]:
    LoyaltyReward.objects.get_or_create(name=rn, defaults={
        'reward_type': 'discount', 'points_required': pts,
        'description': f'{rn} reward', 'is_active': True,
    })

# ---------------------------------------------------------------- e-commerce
store, _ = OnlineStore.objects.get_or_create(name='Shoe Garden Online', defaults={
    'platform': 'custom', 'store_url': 'https://shoegarden.pk',
    'is_active': True, 'auto_sync': True, 'sync_interval_minutes': 30,
    'sync_products': True, 'sync_inventory': True, 'sync_orders': True,
})
for i in range(6):
    o, created = OnlineOrder.objects.get_or_create(
        store=store, order_number=f'WEB-{1000+i}',
        defaults={
            'customer_name': pick(first) + ' ' + pick(last),
            'customer_email': f'webcustomer{i}@example.com',
            'status': pick(['pending', 'processing', 'shipped', 'delivered']),
            'subtotal': Decimal(random.randint(3000, 15000)),
            'total_amount': Decimal(0), 'currency': 'PKR',
        },
    )
    if not created:
        continue
    o.total_amount = o.subtotal
    o.save()
    for p in random.sample(products, random.randint(1, 3)):
        qty = random.randint(1, 2)
        OnlineOrderItem.objects.create(
            order=o, product=p, name=p.name, sku=p.sku,
            quantity=qty, unit_price=p.selling_price,
            total=p.selling_price * qty,
        )

# ---------------------------------------------------------------- notifications
admin_user = User.objects.get(username='admin')
for title, msg, ntype in [
    ('Low stock alert', 'Some products are below minimum stock level.', 'low_stock'),
    ('Welcome', 'Shoe Garden Collection ERP is ready.', 'system'),
]:
    Notification.objects.get_or_create(
        recipient=admin_user, title=title,
        defaults={'notification_type': ntype, 'message': msg},
    )

# ---------------------------------------------------------------- tax
TaxRate.objects.get_or_create(name='Standard Tax', defaults={
    'rate': Decimal('0'), 'is_default': True, 'is_active': True,
    'applies_to': 'All Products',
})
TaxRate.objects.get_or_create(name='Sales Tax', defaults={
    'rate': Decimal('17'), 'is_default': False, 'is_active': True,
    'applies_to': 'All Products',
})

print('Seed complete!')
print(f'  Branches: {Branch.objects.count()}')
print(f'  Products: {Product.objects.count()}')
print(f'  Customers: {Customer.objects.count()}')
print(f'  Users: {User.objects.count()}')
print(f'  Employees: {Employee.objects.count()}')
print(f'  Sales: {Sale.objects.count()}')
print(f'  Purchase Orders: {PurchaseOrder.objects.count()}')
print(f'  Expenses: {Expense.objects.count()}')
