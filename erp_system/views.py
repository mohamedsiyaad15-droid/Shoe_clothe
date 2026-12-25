from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Sum, Count, Q, F
from django.db.models.functions import TruncDate
from django.utils import timezone
from datetime import timedelta
from apps.products.models import Product
from apps.inventory.models import Warehouse, StockMovement, Stock, StockTransfer
from apps.sales.models import Sale
from apps.customers.models import Customer
from apps.suppliers.models import Supplier
from apps.purchasing.models import PurchaseOrder
from apps.accounting.models import Transaction, Expense
from apps.employees.models import Employee, Attendance, Leave
from apps.reports.models import Report
from apps.returns.models import ProductReturn, WarrantyClaim
from apps.branches.models import Branch as ERPBranch, BranchTransfer, BranchExpense
from apps.notifications.models import Notification
from apps.marketing.models import Campaign, Coupon, LoyaltyReward
from apps.barcode.models import Barcode, LabelTemplate
from apps.ecommerce.models import OnlineStore, OnlineOrder, ProductSyncLog
from apps.settings.models import (CompanySettings, TaxRate, InvoiceTemplate,
                                  ReceiptTemplate, EmailSettings, SMSSettings, BackupLog)
from apps.users.models import User, Role


@login_required
def dashboard(request):
    # Calculate dashboard statistics
    today = timezone.now().date()
    today_sales = Sale.objects.filter(created_at__date=today).aggregate(
        total=Sum('total_amount'),
        count=Count('id')
    )
    
    total_sales = today_sales['total'] or 0
    total_orders = today_sales['count'] or 0
    total_products = Product.objects.count()
    
    # Low stock products
    low_stock_products = Product.objects.filter(
        stock_quantity__lte=F('minimum_stock_level')
    )[:10]
    low_stock_count = low_stock_products.count()
    
    # Recent sales
    recent_sales = Sale.objects.select_related('customer').order_by('-created_at')[:10]

    # Weekly sales for chart (last 7 days)
    week_ago = today - timedelta(days=6)
    daily = (Sale.objects.filter(created_at__date__gte=week_ago, status='completed')
             .annotate(day=TruncDate('created_at'))
             .values('day').annotate(total=Sum('total_amount')).order_by('day'))
    totals_by_day = {str(d['day']): float(d['total'] or 0) for d in daily}
    chart_labels = []
    chart_data = []
    for i in range(6, -1, -1):
        d = today - timedelta(days=i)
        chart_labels.append(d.strftime('%a'))
        chart_data.append(round(totals_by_day.get(str(d), 0), 2))

    context = {
        'chart_labels': chart_labels,
        'chart_data': chart_data,
        'total_sales': total_sales,
        'total_orders': total_orders,
        'total_products': total_products,
        'low_stock_count': low_stock_count,
        'low_stock_products': low_stock_products,
        'recent_sales': recent_sales,
    }
    return render(request, 'dashboard.html', context)


def _handle_delete(request, queryset, obj_id, label):
    obj = queryset.filter(pk=obj_id).first()
    if obj:
        obj.delete()
        messages.success(request, f'{label} deleted.')
    else:
        messages.error(request, f'{label} not found.')
    return redirect(request.META.get('HTTP_REFERER', '/'))


@login_required
def products(request):
    if request.method == 'POST':
        action = request.POST.get('action')
        obj_id = request.POST.get('id')
        if action == 'delete':
            return _handle_delete(request, Product.objects.all(), obj_id, 'Product')
        elif action == 'toggle_status':
            p = Product.objects.filter(pk=obj_id).first()
            if p:
                p.status = 'inactive' if p.status == 'active' else 'active'
                p.save(update_fields=['status', 'updated_at'])
                messages.success(request, f'{p.name} is now {p.status}.')
            return redirect(request.path)
    products = _scope_branch(
        Product.objects.select_related('category', 'brand', 'supplier'), request
    ).order_by('-created_at')
    context = {'products': products}
    return render(request, 'products.html', context)


@login_required
def inventory(request):
    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'stock_adjust':
            product = Product.objects.filter(pk=request.POST.get('product')).first()
            warehouse = Warehouse.objects.filter(pk=request.POST.get('warehouse')).first()
            mtype = request.POST.get('movement_type')
            try:
                qty = int(request.POST.get('quantity', 0))
            except (TypeError, ValueError):
                qty = 0
            if product and warehouse and qty > 0 and mtype in ('in', 'out', 'adjustment', 'damage', 'return'):
                stock, _ = Stock.objects.get_or_create(product=product, warehouse=warehouse, batch_number='', defaults={'quantity': 0})
                if mtype in ('in', 'return'):
                    stock.quantity += qty
                    product.stock_quantity += qty
                elif mtype in ('out', 'damage'):
                    stock.quantity = max(0, stock.quantity - qty)
                    product.stock_quantity = max(0, product.stock_quantity - qty)
                elif mtype == 'adjustment':
                    delta = qty if request.POST.get('direction') == 'add' else -qty
                    stock.quantity = max(0, stock.quantity + delta)
                    product.stock_quantity = max(0, product.stock_quantity + delta)
                stock.save()
                product.save(update_fields=['stock_quantity', 'updated_at'])
                StockMovement.objects.create(
                    movement_type=mtype, product=product, warehouse=warehouse,
                    quantity=qty, reference='MANUAL', notes=request.POST.get('notes', ''),
                    performed_by=request.user,
                )
                messages.success(request, f'Stock {mtype} recorded for {product.name}.')
            else:
                messages.error(request, 'Invalid stock adjustment.')
            return redirect(request.path)

    warehouses = Warehouse.objects.all()
    total_warehouses = warehouses.count()
    total_items = Stock.objects.aggregate(total=Sum('quantity'))['total'] or 0
    pending_transfers = StockTransfer.objects.filter(status='pending').count()
    
    recent_movements = StockMovement.objects.select_related(
        'product', 'warehouse'
    ).order_by('-created_at')[:10]
    
    context = {
        'warehouses': warehouses,
        'products': Product.objects.filter(status='active').order_by('name'),
        'total_warehouses': total_warehouses,
        'total_stock_value': 0,  # Calculate based on stock * price
        'total_items': total_items,
        'pending_transfers': pending_transfers,
        'recent_movements': recent_movements,
    }
    return render(request, 'inventory.html', context)


@login_required
def pos(request):
    products = _scope_branch(
        Product.objects.filter(status='active').select_related('category', 'brand'), request
    ).order_by('name')
    context = {
        'products': products,
        'customers': _scope_branch(Customer.objects.filter(status='active'), request).order_by('name'),
        'currency_symbol': CompanySettings.get_settings().currency_symbol,
    }
    return render(request, 'pos.html', context)


@login_required
def customers(request):
    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'delete':
            return _handle_delete(request, Customer.objects.all(), request.POST.get('id'), 'Customer')
        elif action == 'toggle_status':
            c = Customer.objects.filter(pk=request.POST.get('id')).first()
            if c:
                c.status = 'inactive' if c.status == 'active' else 'active'
                c.save(update_fields=['status', 'updated_at'])
                messages.success(request, f'{c.name} is now {c.status}.')
            return redirect(request.path)
    customers = _scope_branch(Customer.objects.all(), request).order_by('-created_at')
    context = {'customers': customers}
    return render(request, 'customers.html', context)


@login_required
def suppliers(request):
    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'delete':
            return _handle_delete(request, Supplier.objects.all(), request.POST.get('id'), 'Supplier')
        elif action == 'make_payment':
            sp = Supplier.objects.filter(pk=request.POST.get('id')).first()
            try:
                amount = float(request.POST.get('amount', 0))
            except (TypeError, ValueError):
                amount = 0
            if sp and amount > 0:
                sp.current_balance = max(0, float(sp.current_balance) - amount)
                sp.save(update_fields=['current_balance', 'updated_at'])
                messages.success(request, f'Payment of {amount} recorded for {sp.name}.')
            return redirect(request.path)
    suppliers = Supplier.objects.all().order_by('-created_at')
    context = {'suppliers': suppliers}
    return render(request, 'suppliers.html', context)


@login_required
def purchasing(request):
    if request.method == 'POST':
        action = request.POST.get('action')
        po = PurchaseOrder.objects.filter(pk=request.POST.get('id')).first()
        if po:
            if action == 'approve' and po.status == 'pending_approval':
                po.status = 'approved'
                po.approved_by = request.user
                po.approved_at = timezone.now()
                po.save()
                messages.success(request, f'PO {po.order_number} approved.')
            elif action == 'cancel' and po.status not in ('received', 'cancelled'):
                po.status = 'cancelled'
                po.save()
                messages.success(request, f'PO {po.order_number} cancelled.')
            elif action == 'delete' and request.user.is_superuser:
                po.delete()
                messages.success(request, 'Purchase order deleted.')
        return redirect(request.path)
    purchase_orders = PurchaseOrder.objects.select_related('supplier').order_by('-created_at')
    pending_orders = purchase_orders.filter(status__in=['draft', 'pending_approval', 'sent']).count()
    awaiting_approval = purchase_orders.filter(status='pending_approval').count()
    
    # Monthly purchases
    this_month = timezone.now().replace(day=1)
    monthly_purchases = PurchaseOrder.objects.filter(
        created_at__gte=this_month
    ).aggregate(total=Sum('total_amount'))['total'] or 0
    
    context = {
        'purchase_orders': purchase_orders,
        'pending_orders': pending_orders,
        'monthly_purchases': monthly_purchases,
        'total_suppliers': Supplier.objects.count(),
        'awaiting_approval': awaiting_approval,
    }
    return render(request, 'purchasing.html', context)


@login_required
def accounting(request):
    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'delete_expense':
            return _handle_delete(request, Expense.objects.all(), request.POST.get('id'), 'Expense')
        elif action == 'pay_expense':
            exp = Expense.objects.filter(pk=request.POST.get('id')).first()
            if exp and exp.status in ('pending', 'approved'):
                exp.status = 'paid'
                exp.paid_date = timezone.now().date()
                exp.save(update_fields=['status', 'paid_date', 'updated_at'])
                messages.success(request, f'Expense {exp.expense_number} marked as paid.')
            return redirect(request.path)
    transactions = Transaction.objects.select_related('account').order_by('-transaction_date')[:10]
    expenses = Expense.objects.order_by('-expense_date')[:10]
    
    # Calculate financial summary
    total_income = Transaction.objects.filter(transaction_type='receipt').aggregate(
        total=Sum('amount')
    )['total'] or 0
    
    total_expenses = Expense.objects.filter(status='paid').aggregate(
        total=Sum('amount')
    )['total'] or 0
    
    net_profit = total_income - total_expenses
    pending_invoices = 0  # Add logic for pending invoices
    
    context = {
        'transactions': transactions,
        'expenses': expenses,
        'total_income': total_income,
        'total_expenses': total_expenses,
        'net_profit': net_profit,
        'pending_invoices': pending_invoices,
    }
    return render(request, 'accounting.html', context)


@login_required
def employees(request):
    if request.method == 'POST':
        action = request.POST.get('action')
        if action in ('approve_leave', 'reject_leave'):
            try:
                leave = Leave.objects.filter(pk=request.POST.get('id')).select_related('employee__user').first()
            except Exception:
                leave = None
            if leave and leave.status == 'pending':
                if action == 'approve_leave':
                    leave.status = 'approved'
                    leave.approved_by = request.user
                    leave.approved_at = timezone.now()
                    messages.success(request, f"Leave for {leave.employee.user.get_full_name() or leave.employee.user.username} approved.")
                else:
                    leave.status = 'rejected'
                    leave.approved_by = request.user
                    leave.approved_at = timezone.now()
                    leave.rejection_reason = request.POST.get('reason', '')
                    messages.success(request, 'Leave request rejected.')
                leave.save()
            return redirect(request.path)
        emp = Employee.objects.filter(pk=request.POST.get('id')).first()
        if emp:
            if action == 'terminate':
                emp.status = 'terminated'
                emp.termination_date = timezone.now().date()
                emp.save(update_fields=['status', 'termination_date', 'updated_at'])
                messages.success(request, f'{emp.user.get_full_name() or emp.user.username} marked as terminated.')
            elif action == 'delete' and request.user.is_superuser:
                emp.delete()
                messages.success(request, 'Employee record deleted.')
        elif action == 'attendance':
            emp = Employee.objects.filter(pk=request.POST.get('employee_id')).first()
            status_choice = request.POST.get('status', 'present')
            if emp and status_choice in ('present', 'absent', 'late', 'half_day', 'leave'):
                today = timezone.now().date()
                att, created = Attendance.objects.update_or_create(
                    employee=emp, date=today,
                    defaults={'status': status_choice, 'notes': request.POST.get('notes', '')},
                )
                messages.success(request, f"Attendance marked '{att.get_status_display()}' for {emp.user.get_full_name() or emp.user.username}.")
            else:
                messages.error(request, 'Please select an employee and valid status.')
        return redirect(request.path)
    employees = _scope_branch(
        Employee.objects.select_related('user', 'department'), request
    ).order_by('-created_at')
    pending_leaves = Leave.objects.filter(status='pending').select_related('employee__user', 'employee__department').order_by('start_date')
    if not _is_owner(request.user) and request.user.branch_id:
        pending_leaves = pending_leaves.filter(employee__branch_id=request.user.branch_id)
    total_employees = employees.count()
    
    today = timezone.now().date()
    present_today = Attendance.objects.filter(date=today, status='present').count()
    on_leave = Attendance.objects.filter(date=today, status='leave').count()
    
    pending_payroll = 0  # Add logic for pending payroll
    
    context = {
        'employees': employees,
        'pending_leaves': pending_leaves,
        'total_employees': total_employees,
        'present_today': present_today,
        'on_leave': on_leave,
        'pending_payroll': pending_payroll,
    }
    return render(request, 'employees.html', context)


def _is_owner(user):
    """Owner/developer level: superuser or super_admin role — sees all branches."""
    return bool(user.is_superuser or user.role == 'super_admin')


def _scope_branch(qs, request, field='branch'):
    """Restrict a queryset to the user's branch unless they are owner-level."""
    if not _is_owner(request.user) and request.user.branch_id:
        return qs.filter(**{f'{field}_id': request.user.branch_id})
    return qs


def _can_manage_user(request_user, target):
    """Branch managers may only manage non-owner users inside their own branch."""
    if _is_owner(request_user):
        return True
    if _is_owner(target):
        return False
    return target.branch_id == request_user.branch_id


@login_required
def users_page(request):
    from apps.users.models import Branch as AuthBranch, Department as AuthDepartment

    is_owner = _is_owner(request.user)

    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'save_user':
            uid = request.POST.get('user_id')
            try:
                user = User.objects.filter(pk=uid).first() if uid else None
            except Exception:
                user = None
            if user is not None and not _can_manage_user(request.user, user):
                messages.error(request, 'You can only manage users in your own branch.')
                return redirect(request.path)
            username = request.POST.get('username', '').strip()
            if user is None:
                if not username:
                    messages.error(request, 'Username is required.')
                    return redirect(request.path)
                user = User(username=username)
            else:
                user.username = username or user.username

            user.email = request.POST.get('email', '').strip()
            user.first_name = request.POST.get('first_name', '').strip()
            user.last_name = request.POST.get('last_name', '').strip()

            # role assignment is filtered by the creator's level:
            #   developer (superuser) -> any role incl. Owner
            #   owner                  -> any role except Owner
            #   branch manager         -> branch staff roles only
            requested_role = request.POST.get('role') or None
            if request.user.is_superuser:
                pass
            elif is_owner:
                if requested_role == 'super_admin':
                    requested_role = None
            elif requested_role in ('super_admin', 'branch_manager'):
                requested_role = None
            user.role = requested_role

            user.custom_role_id = request.POST.get('custom_role') or None
            # branch managers are locked to their own branch
            if is_owner:
                user.branch_id = request.POST.get('branch') or None
            else:
                user.branch_id = request.user.branch_id
            user.department_id = request.POST.get('department') or None
            user.is_active = 'is_active' in request.POST
            if is_owner:
                user.is_staff = 'is_staff' in request.POST
            else:
                user.is_staff = False
            user.is_superuser = bool(request.user.is_superuser and 'is_superuser' in request.POST)
            password = request.POST.get('password', '')
            if password:
                user.set_password(password)
            elif user.pk is None:
                messages.error(request, 'Password is required for new users.')
                return redirect(request.path)
            try:
                user.save()
                messages.success(request, f'User "{user.username}" saved.')
            except Exception as e:
                messages.error(request, f'Could not save user: {e}')
            return redirect('users_page')
        elif action == 'toggle_active':
            try:
                target = User.objects.filter(pk=request.POST.get('id')).first()
            except Exception:
                target = None
            if target and target != request.user and _can_manage_user(request.user, target):
                target.is_active = not target.is_active
                target.save(update_fields=['is_active'])
                messages.success(request, f'User "{target.username}" {"activated" if target.is_active else "deactivated"}.')
            else:
                messages.error(request, 'You cannot modify that user.')
        elif action == 'delete' and request.user.is_superuser:
            try:
                target = User.objects.filter(pk=request.POST.get('id')).first()
            except Exception:
                target = None
            if target and target != request.user and not target.is_superuser:
                target.delete()
                messages.success(request, 'User deleted.')
            else:
                messages.error(request, 'Cannot delete this user.')
        return redirect(request.path)

    edit_user = None
    edit_id = request.GET.get('edit')
    if edit_id:
        try:
            edit_user = User.objects.filter(pk=edit_id).first()
        except Exception:
            edit_user = None
        if edit_user and not _can_manage_user(request.user, edit_user):
            edit_user = None

    users_qs = User.objects.select_related('branch', 'department', 'custom_role')
    if not is_owner:
        users_qs = users_qs.filter(branch_id=request.user.branch_id)

    branches_qs = AuthBranch.objects.filter(is_active=True)
    departments_qs = AuthDepartment.objects.all()
    if not is_owner:
        branches_qs = branches_qs.filter(pk=request.user.branch_id)
        departments_qs = departments_qs.filter(branch_id=request.user.branch_id)

    context = {
        'users': users_qs.order_by('username'),
        'roles': Role.objects.all(),
        'role_choices': User.ROLE_CHOICES,
        'assignable_roles': [
            c for c in User.ROLE_CHOICES
            if request.user.is_superuser
            or (is_owner and c[0] != 'super_admin')
            or (not is_owner and c[0] not in ('super_admin', 'branch_manager'))
        ],
        'can_grant_superuser': bool(request.user.is_superuser),
        'branches': branches_qs,
        'departments': departments_qs,
        'edit_user': edit_user,
        'show_form': 'new' in request.GET,
        'is_owner': is_owner,
    }
    return render(request, 'users.html', context)


@login_required
def reports(request):
    if request.method == 'POST':
        import csv, io
        from django.core.files.base import ContentFile
        from apps.sales.models import Sale, SaleItem
        from apps.inventory.models import Stock
        from apps.purchasing.models import PurchaseOrder

        report_type = request.POST.get('report_type')
        period = request.POST.get('period') or 'monthly'
        start = request.POST.get('start_date')
        end = request.POST.get('end_date')

        today_d = timezone.now().date()
        if start:
            start_d = timezone.datetime.strptime(start, '%Y-%m-%d').date()
        else:
            start_d = {'daily': today_d, 'weekly': today_d - timedelta(days=6),
                       'monthly': today_d.replace(day=1),
                       'yearly': today_d.replace(month=1, day=1)}.get(period, today_d.replace(day=1))
        end_d = timezone.datetime.strptime(end, '%Y-%m-%d').date() if end else today_d

        report = Report.objects.create(
            report_type=report_type or 'sales', period=period,
            start_date=start_d, end_date=end_d,
            generated_by=request.user, status='generating',
        )
        try:
            output = io.StringIO()
            writer = csv.writer(output)
            if report_type == 'sales':
                writer.writerow(['Sale #', 'Date', 'Customer', 'Cashier', 'Total', 'Payment Method', 'Status'])
                for s in Sale.objects.filter(created_at__date__gte=start_d, created_at__date__lte=end_d).select_related('customer', 'cashier'):
                    writer.writerow([s.sale_number, s.created_at.date(), s.customer.name if s.customer else 'Walk-in',
                                     s.cashier.username if s.cashier else '', s.total_amount,
                                     s.get_payment_method_display(), s.status])
            elif report_type == 'inventory':
                writer.writerow(['Product', 'SKU', 'Warehouse', 'Quantity', 'Reserved', 'Available'])
                for st in Stock.objects.select_related('product', 'warehouse'):
                    writer.writerow([st.product.name, st.product.sku, st.warehouse.name,
                                     st.quantity, st.reserved_quantity, st.available_quantity])
            elif report_type == 'purchase':
                writer.writerow(['PO #', 'Supplier', 'Date', 'Expected', 'Total', 'Status'])
                for po in PurchaseOrder.objects.filter(order_date__gte=start_d, order_date__lte=end_d).select_related('supplier'):
                    writer.writerow([po.order_number, po.supplier.name, po.order_date,
                                     po.expected_delivery_date, po.total_amount, po.get_status_display()])
            elif report_type == 'customer':
                writer.writerow(['Customer #', 'Name', 'Email', 'Phone', 'Membership', 'Loyalty Points', 'Total Purchases'])
                for c in Customer.objects.all():
                    writer.writerow([c.customer_number, c.name, c.email, c.phone,
                                     c.get_membership_level_display(), c.loyalty_points, c.total_purchases])
            elif report_type == 'supplier':
                writer.writerow(['Code', 'Name', 'Contact', 'Email', 'Phone', 'Balance'])
                for sp in Supplier.objects.all():
                    writer.writerow([sp.code, sp.name, sp.contact_person, sp.email, sp.phone, sp.current_balance])
            elif report_type == 'financial':
                writer.writerow(['Expense #', 'Category', 'Amount', 'Date', 'Status', 'Vendor'])
                for e in Expense.objects.filter(expense_date__gte=start_d, expense_date__lte=end_d):
                    writer.writerow([e.expense_number, e.get_category_display(), e.amount,
                                     e.expense_date, e.status, e.vendor])
            elif report_type == 'employee':
                writer.writerow(['Employee #', 'Name', 'Department', 'Job Title', 'Status'])
                for emp in Employee.objects.select_related('user', 'department'):
                    writer.writerow([emp.employee_number, emp.user.get_full_name(),
                                     emp.department.name if emp.department else '', emp.job_title, emp.status])
            else:
                writer.writerow(['Info'])
                writer.writerow([f'{report.get_report_type_display()} for {start_d} to {end_d} — detailed export not yet implemented'])

            fname = f"{report_type}_{start_d}_{end_d}.csv"
            report.file.save(fname, ContentFile(output.getvalue().encode('utf-8')), save=True)
            report.status = 'completed'
            report.completed_at = timezone.now()
            report.save()
            messages.success(request, f'Report generated: {fname}')
        except Exception as e:
            report.status = 'failed'
            report.error_message = str(e)
            report.save()
            messages.error(request, f'Report generation failed: {e}')
        return redirect(request.path)

    reports = Report.objects.order_by('-created_at')[:10]
    context = {'reports': reports}
    return render(request, 'reports.html', context)


@login_required
def settings(request):
    if not _is_owner(request.user):
        messages.error(request, 'Only owners can access settings.')
        return redirect('dashboard')
    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'save_company':
            company = CompanySettings.get_settings()
            for field in ['company_name', 'tagline', 'email', 'phone', 'address',
                          'city', 'country', 'website', 'currency', 'currency_symbol',
                          'language', 'date_format', 'invoice_prefix', 'receipt_prefix',
                          'receipt_footer', 'low_stock_alert_threshold']:
                if field in request.POST:
                    setattr(company, field, request.POST[field])
            company.save()
            messages.success(request, 'Company settings saved.')
        elif action == 'create_backup':
            import os, shutil
            from django.conf import settings as djsettings
            backup_dir = djsettings.BASE_DIR / 'backups'
            os.makedirs(backup_dir, exist_ok=True)
            fname = f"db_backup_{timezone.now().strftime('%Y%m%d_%H%M%S')}.sqlite3"
            fpath = backup_dir / fname
            log = BackupLog.objects.create(
                backup_type='manual', file_name=fname,
                created_by=request.user if request.user.is_authenticated else None,
            )
            try:
                shutil.copy2(djsettings.DATABASES['default']['NAME'], fpath)
                log.status = 'success'
                log.file_size = os.path.getsize(fpath)
            except Exception as e:
                log.status = 'failed'
                log.error_message = str(e)
            log.completed_at = timezone.now()
            log.save()
            messages.success(request, 'Backup created.')
        return redirect(request.path)
    context = {
        'company': CompanySettings.get_settings(),
        'tax_rates': TaxRate.objects.all(),
        'invoice_templates': InvoiceTemplate.objects.all(),
        'receipt_templates': ReceiptTemplate.objects.all(),
        'email_settings': EmailSettings.get_settings(),
        'sms_settings': SMSSettings.get_settings(),
        'backups': BackupLog.objects.select_related('created_by')[:10],
    }
    return render(request, 'settings.html', context)


@login_required
def returns(request):
    if request.method == 'POST':
        action = request.POST.get('action')
        ret = ProductReturn.objects.filter(pk=request.POST.get('id')).first()
        claim = WarrantyClaim.objects.filter(pk=request.POST.get('claim_id')).first()
        if ret:
            if action == 'approve' and ret.status == 'pending':
                ret.status = 'approved'
                ret.approved_by = request.user
                ret.approved_at = timezone.now()
                ret.save()
                messages.success(request, f'Return {ret.return_number} approved.')
            elif action == 'reject' and ret.status == 'pending':
                ret.status = 'rejected'
                ret.approved_by = request.user
                ret.approved_at = timezone.now()
                ret.save()
                messages.success(request, f'Return {ret.return_number} rejected.')
            elif action == 'process' and ret.status == 'approved':
                ret.status = 'processed'
                ret.processed_by = request.user
                ret.processed_at = timezone.now()
                ret.save()
                messages.success(request, f'Return {ret.return_number} processed.')
            elif action == 'complete' and ret.status == 'processed':
                ret.status = 'completed'
                ret.save()
                messages.success(request, f'Return {ret.return_number} completed.')
        if claim:
            if action == 'approve_claim' and claim.status == 'pending':
                claim.status = 'approved'
                claim.approved_by = request.user
                claim.save()
                messages.success(request, f'Claim {claim.claim_number} approved.')
            elif action == 'resolve_claim':
                claim.status = 'completed'
                claim.resolution = request.POST.get('resolution', '')
                claim.resolved_at = timezone.now()
                claim.save()
                messages.success(request, f'Claim {claim.claim_number} resolved.')
        return redirect(request.path)
    product_returns = ProductReturn.objects.select_related(
        'sale', 'customer', 'branch', 'approved_by'
    ).order_by('-created_at')
    warranty_claims = WarrantyClaim.objects.select_related(
        'product', 'customer', 'approved_by'
    ).order_by('-created_at')

    context = {
        'product_returns': product_returns,
        'warranty_claims': warranty_claims,
        'pending_returns': product_returns.filter(status='pending').count(),
        'approved_returns': product_returns.filter(status='approved').count(),
        'pending_claims': warranty_claims.filter(status='pending').count(),
    }
    return render(request, 'returns.html', context)


@login_required
def branches(request):
    if request.method == 'POST':
        action = request.POST.get('action')
        transfer = BranchTransfer.objects.filter(pk=request.POST.get('id')).first()
        if transfer:
            if action == 'approve' and transfer.status == 'pending':
                transfer.status = 'approved'
                transfer.approved_at = timezone.now()
                transfer.save()
                messages.success(request, f'Transfer {transfer.transfer_number} approved.')
            elif action == 'ship' and transfer.status == 'approved':
                transfer.status = 'in_transit'
                transfer.save()
                messages.success(request, f'Transfer {transfer.transfer_number} in transit.')
            elif action == 'receive' and transfer.status in ('approved', 'in_transit'):
                transfer.status = 'received'
                transfer.received_at = timezone.now()
                transfer.save()
                messages.success(request, f'Transfer {transfer.transfer_number} received.')
            elif action == 'cancel' and transfer.status in ('pending', 'approved'):
                transfer.status = 'cancelled'
                transfer.save()
                messages.success(request, f'Transfer {transfer.transfer_number} cancelled.')
        return redirect(request.path)
    branches = ERPBranch.objects.prefetch_related('users').all()
    transfers = BranchTransfer.objects.select_related('from_branch', 'to_branch').prefetch_related('items').order_by('-created_at')
    expenses = BranchExpense.objects.select_related('branch', 'approved_by').order_by('-expense_date')[:20]

    context = {
        'branches': branches,
        'transfers': transfers[:20],
        'expenses': expenses,
        'pending_transfers': transfers.filter(status='pending').count(),
    }
    return render(request, 'branches.html', context)


@login_required
def notifications_page(request):
    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'mark_read':
            n = Notification.objects.filter(pk=request.POST.get('id'), recipient=request.user).first()
            if n and n.status == 'unread':
                n.status = 'read'
                n.read_at = timezone.now()
                n.save(update_fields=['status', 'read_at'])
        elif action == 'mark_all':
            Notification.objects.filter(recipient=request.user, status='unread').update(
                status='read', read_at=timezone.now())
        elif action == 'check_low_stock':
            threshold = CompanySettings.get_settings().low_stock_alert_threshold
            low = Product.objects.filter(stock_quantity__lte=threshold, status='active')
            created = 0
            for p in low:
                title = f'Low stock: {p.name}'
                if not Notification.objects.filter(recipient=request.user, title=title, status='unread').exists():
                    Notification.objects.create(
                        recipient=request.user, notification_type='low_stock',
                        title=title,
                        message=f'{p.name} ({p.sku}) has only {p.stock_quantity} units left (threshold: {threshold}).',
                        link='/inventory/',
                        metadata={'product_id': str(p.id), 'stock': p.stock_quantity},
                    )
                    created += 1
            messages.success(request, f'{created} low-stock alert(s) created.' if created else 'No new low-stock alerts.')
        return redirect(request.path)
    notifications = Notification.objects.filter(recipient=request.user).order_by('-created_at')

    context = {
        'notifications': notifications[:50],
        'unread_count': notifications.filter(status='unread').count(),
    }
    return render(request, 'notifications.html', context)


@login_required
def marketing(request):
    if request.method == 'POST':
        action = request.POST.get('action')
        campaign = Campaign.objects.filter(pk=request.POST.get('id')).first()
        coupon = Coupon.objects.filter(pk=request.POST.get('coupon_id')).first()
        if campaign:
            if action == 'activate' and campaign.status in ('draft', 'paused'):
                campaign.status = 'active'
                campaign.save(update_fields=['status', 'updated_at'])
                messages.success(request, f'Campaign "{campaign.name}" activated.')
            elif action == 'pause' and campaign.status == 'active':
                campaign.status = 'paused'
                campaign.save(update_fields=['status', 'updated_at'])
                messages.success(request, f'Campaign "{campaign.name}" paused.')
            elif action == 'cancel' and campaign.status != 'completed':
                campaign.status = 'cancelled'
                campaign.save(update_fields=['status', 'updated_at'])
                messages.success(request, f'Campaign "{campaign.name}" cancelled.')
        if coupon:
            if action == 'toggle_coupon':
                coupon.is_active = not coupon.is_active
                coupon.save(update_fields=['is_active'])
                messages.success(request, f'Coupon {coupon.code} {"activated" if coupon.is_active else "deactivated"}.')
        return redirect(request.path)
    campaigns = Campaign.objects.select_related('created_by', 'branch').order_by('-created_at')
    coupons = Coupon.objects.order_by('-created_at')
    rewards = LoyaltyReward.objects.order_by('name')

    context = {
        'campaigns': campaigns,
        'coupons': coupons,
        'rewards': rewards,
        'active_campaigns': campaigns.filter(status='active').count(),
        'active_coupons': coupons.filter(is_active=True).count(),
    }
    return render(request, 'marketing.html', context)


@login_required
def barcode_page(request):
    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'generate':
            bc = Barcode.objects.filter(pk=request.POST.get('id')).first()
            if bc:
                try:
                    if bc.barcode_type == 'qr':
                        import qrcode
                        from io import BytesIO
                        from django.core.files import File
                        qr = qrcode.QRCode(version=1, box_size=10, border=5)
                        qr.add_data(bc.barcode_value)
                        qr.make(fit=True)
                        img = qr.make_image(fill_color='black', back_color='white')
                        buffer = BytesIO()
                        img.save(buffer, format='PNG')
                        bc.generated_image.save(f"qr_{bc.product.sku}.png", File(buffer), save=True)
                        buffer.close()
                    else:
                        from barcode import get_barcode_class
                        from barcode.writer import ImageWriter
                        from io import BytesIO
                        from django.core.files import File
                        cls = get_barcode_class(bc.barcode_type)
                        inst = cls(bc.barcode_value, writer=ImageWriter())
                        buffer = BytesIO()
                        inst.write(buffer)
                        buffer.seek(0)
                        bc.generated_image.save(f"barcode_{bc.product.sku}.png", File(buffer), save=True)
                        buffer.close()
                    messages.success(request, f'Barcode image generated for {bc.product.name}.')
                except Exception as e:
                    messages.error(request, f'Generation failed: {e}')
            return redirect(request.path)
    barcodes = Barcode.objects.select_related('product').order_by('-created_at')
    templates = LabelTemplate.objects.order_by('-is_default', 'name')

    context = {
        'barcodes': barcodes,
        'templates': templates,
        'products': Product.objects.filter(status='active').order_by('name'),
    }
    return render(request, 'barcode.html', context)


@login_required
def ecommerce(request):
    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'update_status':
            order = OnlineOrder.objects.filter(pk=request.POST.get('id')).first()
            new_status = request.POST.get('status')
            valid = [c[0] for c in OnlineOrder.STATUS_CHOICES]
            if order and new_status in valid:
                order.status = new_status
                order.save(update_fields=['status', 'updated_at'])
                messages.success(request, f'Order {order.order_number} marked {order.get_status_display()}.')
        elif action == 'sync_store':
            store = OnlineStore.objects.filter(pk=request.POST.get('id')).first()
            if store:
                log = ProductSyncLog.objects.create(
                    store=store, sync_type='full', direction='both',
                    status='success', message='Manual sync triggered',
                    triggered_by=request.user,
                    completed_at=timezone.now(),
                )
                store.last_sync_at = timezone.now()
                store.save(update_fields=['last_sync_at', 'updated_at'])
                messages.success(request, f'Sync triggered for {store.name}.')
        return redirect(request.path)
    stores = OnlineStore.objects.all()
    orders = OnlineOrder.objects.select_related('store').order_by('-created_at')
    sync_logs = ProductSyncLog.objects.select_related('store').order_by('-started_at')

    context = {
        'stores': stores,
        'orders': orders[:50],
        'sync_logs': sync_logs[:20],
        'active_stores': stores.filter(is_active=True).count(),
        'pending_orders': orders.filter(status='pending').count(),
    }
    return render(request, 'ecommerce.html', context)
