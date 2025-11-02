<#
run.ps1 - simple runner for Windows PowerShell

What it does:
- creates a virtual environment in .venv (if missing)
- activates the venv
- installs dependencies from requirements.txt
- runs makemigrations and migrate
- starts the Django dev server detached (no autoreload)

Usage: Open PowerShell in the repo root and run:
    .\run.ps1
#>

Write-Host "== Simple runner: create venv, install deps, migrate, start server =="

if (-not (Test-Path -Path ".venv")) {
    Write-Host "Creating virtual environment .venv..."
    python -m venv .venv
}

Write-Host "Activating venv and installing dependencies..."
. .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

Write-Host "Applying migrations..."
python manage.py makemigrations --noinput
python manage.py migrate --noinput

Write-Host "If you haven't created a superuser, run: python manage.py createsuperuser"

Write-Host "Starting Django dev server detached on http://127.0.0.1:8000/"
Start-Process -FilePath ".\.venv\Scripts\python.exe" -ArgumentList "manage.py", "runserver", "127.0.0.1:8000", "--noreload" -WindowStyle Hidden

Write-Host "Server started (detached). Visit http://127.0.0.1:8000/"
