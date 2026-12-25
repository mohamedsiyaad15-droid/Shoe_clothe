# ERP System - Shoe Garden Collection

A comprehensive, enterprise-grade ERP (Enterprise Resource Planning) system built with Django for Shoe Garden Collection, a retail business selling men's shoes, sneakers, formal shoes, boots, sandals, loafers, sports shoes, men's clothing (t-shirts, shirts, polo shirts, hoodies, jackets, jeans, trousers, shorts, suits) and fashion accessories (belts, wallets, caps, socks, watches, sunglasses, bags, perfumes).

## Features

### Core Modules

1. **Dashboard**
   - Daily, weekly, monthly, and yearly sales analytics
   - Revenue and profit overview
   - Inventory summary with low-stock alerts
   - Best-selling products tracking
   - Recent sales and purchases
   - Customer statistics
   - Employee performance metrics
   - Expense summary
   - Interactive charts and graphs

2. **User & Role Management**
   - Multi-role support (Super Admin, Branch Manager, Accountant, Cashier, etc.)
   - Custom permissions system
   - Activity logs and login history
   - Two-factor authentication support
   - QR code generation for users

3. **Product Management**
   - Comprehensive product catalog with categories:
     - Shoes & Footwear (men's shoes, sneakers, formal shoes, boots, sandals, loafers, sports shoes)
     - Men's Clothing (t-shirts, shirts, polo shirts, hoodies, jackets, jeans, trousers, shorts, suits)
     - Fashion Accessories (belts, wallets, caps, socks, watches, sunglasses, bags, perfumes)
   - SKU/Barcode management
   - Multi-attribute products (material, color, size, etc.)
   - Price history tracking
   - Product reviews and ratings
   - Image management

4. **Inventory Management**
   - Real-time inventory tracking
   - Multi-warehouse support
   - Barcode scanning integration
   - Stock in/out management
   - Stock transfers between warehouses
   - Stock adjustments
   - Physical stock count
   - Batch tracking
   - Low-stock and overstock alerts

5. **Point of Sale (POS)**
   - Fast checkout system
   - Barcode scanner support
   - Product and customer search
   - Discounts, promotions, and coupons
   - Multiple payment methods
   - Split payments
   - Gift receipts
   - Returns and exchanges
   - Receipt printing
   - Offline mode support
   - Cash drawer management

6. **Customer Relationship Management (CRM)**
   - Customer profiles with purchase history
   - Loyalty points system
   - Membership levels (Bronze, Silver, Gold, Platinum)
   - Customer credit accounts
   - SMS and email notifications
   - Birthday reminders
   - Customer preferences
   - Feedback management

7. **Supplier Management**
   - Supplier profiles and contact management
   - Purchase history tracking
   - Outstanding balances
   - Payment management
   - Supplier performance metrics
   - Document management
   - Agreements and contracts

8. **Purchasing**
   - Purchase order management
   - Goods received tracking
   - Purchase returns
   - Supplier invoices
   - Approval workflow
   - Cost analysis

9. **Accounting & Finance**
   - Chart of accounts
   - Journal entries
   - Transaction management
   - Bank accounts and reconciliation
   - Budget management
   - Tax management
   - Financial reports
   - Expense tracking

10. **Employee Management**
    - Employee records and profiles
    - Department management
    - Attendance tracking
    - Payroll processing
    - Leave management
    - Performance reviews
    - Commission tracking

11. **Reports & Analytics**
    - Sales reports
    - Inventory reports
    - Purchase reports
    - Customer reports
    - Supplier reports
    - Financial reports
    - Tax reports
    - Employee reports
    - Best-selling products
    - Slow-moving products
    - Dead stock reports
    - Export to PDF and Excel

12. **Marketing**
    - Promotional campaigns
    - Discount campaigns
    - Coupons management
    - Loyalty rewards
    - SMS and email marketing

13. **Returns & Warranty**
    - Product returns processing
    - Exchanges management
    - Refund approvals
    - Warranty claims
    - Damaged products tracking

14. **Multi-Branch Management**
    - Multiple store support
    - Branch inventory
    - Branch transfers
    - Branch sales tracking
    - Branch expenses
    - Branch reporting

15. **Notifications**
    - Low-stock alerts
    - New purchase alerts
    - Sales alerts
    - Payment reminders
    - Supplier reminders
    - Employee notifications
    - Custom notification preferences

16. **Barcode & QR Code**
    - Barcode generation (EAN-13, UPC, Code 128, etc.)
    - Barcode printing
    - QR code generation
    - Label printing
    - Barcode scanning support

## Technology Stack

- **Backend**: Django 5.0.1
- **Frontend**: Django Templates with modern CSS
- **API Framework**: Django REST Framework 3.14.0
- **Database**: PostgreSQL
- **Authentication**: JWT (Simple JWT)
- **Task Queue**: Celery with Redis
- **File Storage**: Django-storages (S3 compatible)
- **Barcode Generation**: python-barcode, qrcode
- **PDF Generation**: ReportLab
- **Excel Export**: openpyxl, pandas
- **Data Import/Export**: django-import-export
- **Rich Text**: Django CKEditor
- **Audit Logging**: django-audit-log
- **API Documentation**: drf-spectacular (OpenAPI/Swagger)
- **Charts**: Chart.js
- **Production Server**: Gunicorn
- **Static Files**: Whitenoise

## Installation

### Prerequisites

- Python 3.8+
- PostgreSQL 12+
- Redis server

### Backend Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd myproject
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

5. **Set up PostgreSQL database**
   ```bash
   createdb erp_db
   ```

6. **Run migrations**
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

7. **Create superuser**
   ```bash
   python manage.py createsuperuser
   ```

8. **Start Redis server**
   ```bash
   redis-server
   ```

9. **Start Celery worker** (in separate terminal)
   ```bash
   celery -A erp_system worker -l info
   ```

10. **Start Celery beat** (for scheduled tasks)
    ```bash
    celery -A erp_system beat -l info
    ```

11. **Run development server**
    ```bash
    python manage.py runserver
    ```

The application will be available at `http://localhost:8000`

### Access Points

- **Web Interface**: `http://localhost:8000`
- **Admin Panel**: `http://localhost:8000/admin`
- **API Documentation**: `http://localhost:8000/api/docs/`
- **API Schema**: `http://localhost:8000/api/schema/`

## Project Structure

```
myproject/
├── apps/
│   ├── users/              # User management & authentication
│   ├── products/           # Product management
│   ├── inventory/          # Inventory management
│   ├── sales/              # Point of Sale
│   ├── customers/          # CRM
│   ├── suppliers/          # Supplier management
│   ├── purchasing/         # Purchasing module
│   ├── accounting/         # Accounting & Finance
│   ├── employees/          # Employee management
│   ├── reports/            # Reports & Analytics
│   ├── marketing/          # Marketing module
│   ├── returns/            # Returns & Warranty
│   ├── branches/           # Multi-Branch management
│   ├── notifications/      # Notification system
│   └── barcode/            # Barcode & QR Code
├── erp_system/
│   ├── settings.py         # Django settings
│   ├── urls.py             # Main URL configuration
│   ├── views.py            # Frontend views
│   ├── wsgi.py             # WSGI configuration
│   ├── asgi.py             # ASGI configuration
│   └── celery.py           # Celery configuration
├── templates/              # Django templates
│   ├── base.html           # Base template
│   ├── dashboard.html      # Dashboard page
│   ├── products.html       # Products page
│   ├── inventory.html      # Inventory page
│   ├── pos.html            # POS page
│   ├── customers.html      # Customers page
│   ├── suppliers.html      # Suppliers page
│   ├── purchasing.html     # Purchasing page
│   ├── accounting.html     # Accounting page
│   ├── employees.html      # Employees page
│   ├── reports.html        # Reports page
│   └── settings.html       # Settings page
├── manage.py               # Django management script
├── requirements.txt        # Python dependencies
├── .env.example           # Environment variables template
└── README.md              # This file
```

## API Endpoints

### Authentication
- `POST /api/auth/login/` - User login
- `POST /api/auth/logout/` - User logout
- `POST /api/auth/change-password/` - Change password
- `GET /api/auth/me/` - Get current user info

### Products
- `GET /api/products/products/` - List products
- `POST /api/products/products/` - Create product
- `GET /api/products/categories/` - List categories
- `GET /api/products/brands/` - List brands
- `GET /api/products/suppliers/` - List suppliers

### Inventory
- `GET /api/inventory/warehouses/` - List warehouses
- `GET /api/inventory/stocks/` - List stock
- `GET /api/inventory/stock-transfers/` - List stock transfers
- `GET /api/inventory/low-stock-alerts/` - Low stock alerts

### Sales (POS)
- `GET /api/sales/sales/` - List sales
- `POST /api/sales/sales/` - Create sale
- `GET /api/sales/cash-drawers/` - List cash drawers
- `GET /api/sales/refunds/` - List refunds

### Customers
- `GET /api/customers/customers/` - List customers
- `POST /api/customers/customers/` - Create customer
- `POST /api/customers/customers/{id}/add_loyalty_points/` - Add loyalty points

### Suppliers
- `GET /api/suppliers/suppliers/` - List suppliers
- `POST /api/suppliers/suppliers/` - Create supplier
- `POST /api/suppliers/suppliers/{id}/make_payment/` - Make payment

### Purchasing
- `GET /api/purchasing/purchase-orders/` - List purchase orders
- `POST /api/purchasing/purchase-orders/` - Create purchase order
- `POST /api/purchasing/purchase-orders/{id}/approve/` - Approve PO

### Accounting
- `GET /api/accounting/accounts/` - List accounts
- `GET /api/accounting/journal-entries/` - List journal entries
- `GET /api/accounting/expenses/` - List expenses

### Employees
- `GET /api/employees/employees/` - List employees
- `GET /api/employees/attendance/` - List attendance
- `GET /api/employees/payrolls/` - List payrolls

## Security Features

- JWT-based authentication
- Role-based access control (RBAC)
- Two-factor authentication support
- Password encryption
- Audit logging
- Session management
- API rate limiting (can be configured)
- CORS support
- SQL injection protection (Django ORM)
- XSS protection
- CSRF protection

## Deployment

### Production Deployment

1. **Set environment variables**
   ```bash
   DEBUG=False
   ALLOWED_HOSTS=yourdomain.com
   SECRET_KEY=your-production-secret-key
   DB_NAME=production_db
   DB_USER=production_user
   DB_PASSWORD=strong-password
   ```

2. **Collect static files**
   ```bash
   python manage.py collectstatic
   ```

3. **Use Gunicorn as production server**
   ```bash
   gunicorn erp_system.wsgi:application --bind 0.0.0.0:8000
   ```

4. **Configure Nginx as reverse proxy** (recommended)

5. **Set up SSL/TLS** (using Let's Encrypt or similar)

### Cloud Deployment

The system can be deployed on:
- AWS (EC2, RDS, ElastiCache)
- Google Cloud Platform
- Azure
- DigitalOcean
- Heroku

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is proprietary software. All rights reserved.

## Support

For support and documentation, please contact the development team.

## Roadmap

- [ ] Advanced analytics dashboard
- [ ] AI-powered inventory forecasting
- [ ] Integration with payment gateways
- [ ] Multi-language support
- [ ] Multi-currency support
- [ ] Mobile app (React Native)
- [ ] E-commerce integration
