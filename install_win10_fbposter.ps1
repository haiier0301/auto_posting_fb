param(
    # Thư mục project, mặc định là thư mục chứa script
    [string]$ProjectDir = "$PSScriptRoot"
)

Write-Host "=== Facebook Auto Poster - Windows 10 Installer ===" -ForegroundColor Cyan
Write-Host "Project dir: $ProjectDir"
Set-Location $ProjectDir

# 1. Kiểm tra python
Write-Host "`n[1/6] Kiểm tra Python..." -ForegroundColor Yellow
$python = Get-Command python -ErrorAction SilentlyContinue
if (-not $python) {
    Write-Host "❌ Không tìm thấy 'python' trong PATH." -ForegroundColor Red
    Write-Host "Vui lòng cài Python 3 (và chọn Add to PATH) rồi chạy lại script."
    exit 1
}
$version = python -c "import sys; print(sys.version.split()[0])"
Write-Host "✅ Python: $version"

# 2. Tạo virtualenv
Write-Host "`n[2/6] Tạo virtualenv 'venv'..." -ForegroundColor Yellow
if (-not (Test-Path "$ProjectDir\venv")) {
    python -m venv venv
    if ($LASTEXITCODE -ne 0) {
        Write-Host "❌ Lỗi tạo virtualenv." -ForegroundColor Red
        exit 1
    }
} else {
    Write-Host "ℹ️  'venv' đã tồn tại, bỏ qua bước tạo." -ForegroundColor DarkYellow
}

# 3. Activate venv
Write-Host "`n[3/6] Kích hoạt virtualenv..." -ForegroundColor Yellow
$activatePath = Join-Path $ProjectDir "venv\Scripts\Activate.ps1"
if (-not (Test-Path $activatePath)) {
    Write-Host "❌ Không tìm thấy $activatePath" -ForegroundColor Red
    exit 1
}
& $activatePath

# 4. Cài requirements
Write-Host "`n[4/6] Cài dependencies từ requirements.txt..." -ForegroundColor Yellow
pip install --upgrade pip
if ($LASTEXITCODE -ne 0) {
    Write-Host "❌ Lỗi nâng cấp pip." -ForegroundColor Red
    exit 1
}
pip install -r requirements.txt
if ($LASTEXITCODE -ne 0) {
    Write-Host "❌ Lỗi cài packages từ requirements.txt." -ForegroundColor Red
    exit 1
}

# 5. Cài Playwright browsers (Chromium)
Write-Host "`n[5/6] Cài Playwright Chromium..." -ForegroundColor Yellow
python -m playwright install chromium
if ($LASTEXITCODE -ne 0) {
    Write-Host "❌ Lỗi cài Playwright Chromium." -ForegroundColor Red
    exit 1
}

# 6. Chuẩn bị Django (.env, migrate, seed)
Write-Host "`n[6/6] Chuẩn bị Django (migrate, seed config)..." -ForegroundColor Yellow

# Tạo .env nếu chưa có
$envFile = Join-Path $ProjectDir ".env"
$envExample = Join-Path $ProjectDir "env.example"
if (-not (Test-Path $envFile) -and (Test-Path $envExample)) {
    Copy-Item $envExample $envFile
    Write-Host "✅ Đã copy env.example -> .env (nhớ chỉnh sửa lại giá trị phù hợp)." -ForegroundColor Green
}

# Migrate DB
python manage.py migrate
if ($LASTEXITCODE -ne 0) {
    Write-Host "❌ Lỗi migrate database." -ForegroundColor Red
    exit 1
}

# Seed FacebookConfig (selectors)
python manage.py seed_facebook_config
if ($LASTEXITCODE -ne 0) {
    Write-Host "⚠️  seed_facebook_config lỗi hoặc đã chạy trước đó, bỏ qua." -ForegroundColor DarkYellow
} else {
    Write-Host "✅ Đã seed FacebookConfig." -ForegroundColor Green
}

Write-Host "`n✅ CÀI ĐẶT HOÀN TẤT!" -ForegroundColor Green
Write-Host "Tiếp theo bạn nên:" -ForegroundColor Cyan
Write-Host "  1) (Tuỳ chọn) Tạo admin:" -ForegroundColor Gray
Write-Host "       python manage.py createsuperuser"
Write-Host "  2) Chạy server dev:" -ForegroundColor Gray
Write-Host "       python manage.py runserver 0.0.0.0:8000"
Write-Host ""
Write-Host "Trong PowerShell, khi muốn dùng lại venv:" -ForegroundColor Cyan
Write-Host "  cd `"$ProjectDir`""
Write-Host "  .\venv\Scripts\Activate.ps1"
Write-Host "  python manage.py runserver"