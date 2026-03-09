param(
    # Project directory, defaults to script location
    [string]$ProjectDir = "$PSScriptRoot"
)

$ErrorActionPreference = "Stop"

Write-Host "=== Facebook Auto Poster - Windows 10 Installer ===" -ForegroundColor Cyan
Write-Host "Project dir: $ProjectDir"
Set-Location $ProjectDir

# 1. Check Python
Write-Host "`n[1/6] Checking Python..." -ForegroundColor Yellow
$python = Get-Command python -ErrorAction SilentlyContinue
if (-not $python) {
    Write-Host "ERROR: 'python' not found in PATH." -ForegroundColor Red
    Write-Host "Please install Python 3 and select 'Add to PATH', then run this script again."
    exit 1
}
$versionOutput = python --version 2>&1
Write-Host "Python: $versionOutput"

# 2. Create virtualenv
Write-Host "`n[2/6] Creating virtualenv 'venv'..." -ForegroundColor Yellow
$venvPath = Join-Path $ProjectDir "venv"
if (-not (Test-Path $venvPath)) {
    python -m venv venv
    if ($LASTEXITCODE -ne 0) {
        Write-Host "ERROR: Failed to create virtualenv." -ForegroundColor Red
        exit 1
    }
} else {
    Write-Host "venv already exists, skipping creation." -ForegroundColor DarkYellow
}

# 3. Activate venv
Write-Host "`n[3/6] Activating virtualenv..." -ForegroundColor Yellow
$activatePath = Join-Path $venvPath "Scripts\Activate.ps1"
if (-not (Test-Path $activatePath)) {
    Write-Host "ERROR: Cannot find $activatePath" -ForegroundColor Red
    exit 1
}
& $activatePath

# 4. Install requirements
Write-Host "`n[4/6] Installing dependencies from requirements.txt..." -ForegroundColor Yellow
python -m pip install --upgrade pip
if ($LASTEXITCODE -ne 0) {
    Write-Host "WARNING: Failed to upgrade pip (you can run the suggested command manually later)." -ForegroundColor DarkYellow
}
python -m pip install -r requirements.txt
if ($LASTEXITCODE -ne 0) {
    Write-Host "ERROR: Failed to install packages from requirements.txt." -ForegroundColor Red
    exit 1
}

# 5. Install Playwright browsers (Chromium)
Write-Host "`n[5/6] Installing Playwright Chromium..." -ForegroundColor Yellow
python -m playwright install chromium
if ($LASTEXITCODE -ne 0) {
    Write-Host "ERROR: Failed to install Playwright Chromium." -ForegroundColor Red
    exit 1
}

# 6. Prepare Django (.env, migrate, seed)
Write-Host "`n[6/6] Preparing Django (.env, migrate, seed config)..." -ForegroundColor Yellow

# Create .env from env.example if needed
$envFile = Join-Path $ProjectDir ".env"
$envExample = Join-Path $ProjectDir "env.example"
if (-not (Test-Path $envFile) -and (Test-Path $envExample)) {
    Copy-Item $envExample $envFile
    Write-Host "Created .env from env.example (edit values as needed)." -ForegroundColor Green
}

# Migrate DB
python manage.py migrate
if ($LASTEXITCODE -ne 0) {
    Write-Host "ERROR: migrate failed." -ForegroundColor Red
    exit 1
}

# Seed FacebookConfig (selectors)
python manage.py seed_facebook_config
if ($LASTEXITCODE -ne 0) {
    Write-Host "Warning: seed_facebook_config failed or already applied, continuing..." -ForegroundColor DarkYellow
} else {
    Write-Host "FacebookConfig seeded successfully." -ForegroundColor Green
}

Write-Host "`n=== SETUP COMPLETED ===" -ForegroundColor Green
Write-Host "Next steps:" -ForegroundColor Cyan
Write-Host "  1) (Optional) Create admin user:" -ForegroundColor Gray
Write-Host "       python manage.py createsuperuser"
Write-Host "  2) Run development server:" -ForegroundColor Gray
Write-Host "       python manage.py runserver 0.0.0.0:8000"
Write-Host ""
Write-Host "To reuse the virtualenv later:" -ForegroundColor Cyan
Write-Host "  cd `"$ProjectDir`""
Write-Host "  .\venv\Scripts\Activate.ps1"
Write-Host "  python manage.py runserver"