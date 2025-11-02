# Multi-Tenant E-Commerce Backend (Django + DRF + JWT)

Small, runnable example of a multi-tenant e-commerce backend built with Django, Django REST Framework and JWT (Simple JWT). It demonstrates row-level multi-tenancy (tenant FK on models), role-based access control (owner, staff, customer) and embedding tenant/role claims in JWT tokens.

This repository is intended as a starting point and demonstration — not production-ready. See "Production notes" below for recommended improvements.

## Quickstart (Windows PowerShell)

1. Create and activate a venv and install dependencies:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

2. Create database schema and a superuser (for admin):

```powershell
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
```

3. Run the dev server:

```powershell
python manage.py runserver
```

4. Open the admin to create tenants and users:

Visit http://127.0.0.1:8000/admin/ and log in with the superuser. Create a `Tenant` and then create users (assign them the tenant and a `role`).

## API Overview

Base path: `/api/`

- POST `/api/auth/register/` — Register a user. Body: {"username","password","email","role","tenant"}
- POST `/api/auth/login/` — Obtain JWT pair (access + refresh). Access token includes `tenant_id` and `role` claims.
- GET/POST/PUT/PATCH/DELETE `/api/products/` — Product CRUD restricted to the user's tenant.
- GET/POST/PUT/PATCH/DELETE `/api/orders/` — Order CRUD restricted to the user's tenant.
- POST `/api/orders/place/` — Place an order (customer-facing). Body should include `items` (list) and `total`.

Authentication: Bearer access token. Example header:

Authorization: Bearer <access_token>

Example login + call (using curl):

```powershell
# get tokens
curl -X POST http://127.0.0.1:8000/api/auth/login/ -H "Content-Type: application/json" -d '{"username":"owner1","password":"password"}'

# use access token returned in previous step
curl -H "Authorization: Bearer <ACCESS_TOKEN>" http://127.0.0.1:8000/api/products/
```

## Sample data creation (Django shell)

If you prefer to seed quickly from the shell:

```powershell
python manage.py shell
from store.models import Tenant, User
tenant = Tenant.objects.create(name='Demo Store', domain='demo.local', contact_email='owner@demo')
u = User.objects.create_user(username='owner1', password='password', role='owner', tenant=tenant)
exit()
```

Now log in with `owner1` and use the JWT token to call the product/order APIs.

## How multi-tenancy is implemented

- Row-level tenancy: `Tenant` model represents a vendor; `Product` and `Order` include a `tenant` ForeignKey. All viewsets filter querysets by `request.user.tenant`, ensuring users only access their tenant's data.
- Admin/management: Tenant and users can be created via the Django admin or script. In production you can implement subdomain/host routing to resolve tenant automatically.

## Role-based access control (RBAC)

- `User.role` (owner|staff|customer) determines allowed actions.
- JWT enhancement: A custom token serializer (`MyTokenObtainPairSerializer`) injects `role` and `tenant_id` into the access token claims. Services can rely on the token for quick authorization decisions.
- Permissions: Custom DRF permission classes check user role and object tenant equality. `OwnerOrStaffForWrite` allows safe methods to authenticated users and write methods to `owner` and `staff`.

## Security & production notes

- Use HTTPS everywhere. Don't run with DEBUG=True in production.
- Tenant resolution: consider domain/subdomain-based tenant resolution middleware instead of relying on `request.user.tenant` alone.
- Orders: the sample `Order` model uses a JSONField for items and doesn't handle inventory or transactional integrity. Replace with normalized models and DB transactions for production.
- Add tests, request validation, rate limiting, logging, and monitoring.

## Repository

The project repository is hosted on GitHub:

https://github.com/nirajkumaryadav/tenant-ecom

## Demo steps (what to show during your presentation)

1. Start the project (PowerShell):

```powershell
# from repo root
.\run.ps1

# create superuser if not created yet
python manage.py createsuperuser
```

2. Open the admin at http://127.0.0.1:8000/admin/ and create a `Tenant` (e.g. `Demo Store`).

3. Create an owner user in admin and assign the `tenant` and `role = owner` (or use the register endpoint).

4. Obtain JWT tokens (login):

```powershell
# replace username/password as needed
Invoke-RestMethod -Uri 'http://127.0.0.1:8000/api/auth/login/' -Method POST -ContentType 'application/json' -Body '{"username":"owner1","password":"password"}' | ConvertTo-Json
```

5. Use the access token to call product APIs (PowerShell example):

```powershell
$token = '<ACCESS_TOKEN>'
Invoke-RestMethod -Uri 'http://127.0.0.1:8000/api/products/' -Method GET -Headers @{ Authorization = "Bearer $token" }
```

6. Place an order (customer):

```powershell
# POST to /api/orders/place/ with items and total
Invoke-RestMethod -Uri 'http://127.0.0.1:8000/api/orders/place/' -Method POST -ContentType 'application/json' -Headers @{ Authorization = "Bearer $token" } -Body '{"items":[{"product_id":1,"qty":1,"price":"9.99"}],"total":"9.99"}'
```

What to highlight:

- The access token contains `tenant_id` and `role` claims (visible in jwt.io) — used for tenant-scoped authorization.
- Products and Orders are filtered by `request.user.tenant` so each vendor only sees their own data.
- Roles: owner (full), staff (products/orders), customer (place/view orders).
