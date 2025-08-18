# Bootstrap local dev on Windows PowerShell
param(
  [switch]$SkipInstall
)

Write-Host "[1/4] Python venv (3.12 recommended)" -ForegroundColor Cyan
if (-not (Test-Path .venv)) {
  if (Get-Command py -ErrorAction SilentlyContinue) {
    py -3.12 -m venv .venv
  } else {
    Write-Warning "'py' launcher not found. Using default 'python' to create venv. Ensure Python 3.12 is installed."
    python -m venv .venv
  }
}

$envPath = Join-Path (Get-Location) ".venv/Scripts/Activate.ps1"
. $envPath

if (-not $SkipInstall) {
  Write-Host "[2/4] Upgrading pip/setuptools/wheel" -ForegroundColor Cyan
  python -m pip install --upgrade pip setuptools wheel
  Write-Host "[3/4] Installing requirements" -ForegroundColor Cyan
  pip install -r requirements.txt
  Write-Host "[Optional] Install Playwright browsers" -ForegroundColor Yellow
  try { playwright install chromium } catch { Write-Warning "Playwright browser install skipped." }
}

Write-Host "[4/4] Running Alembic migrations" -ForegroundColor Cyan
alembic upgrade head

Write-Host "Done. Run server with:" -ForegroundColor Green
Write-Host "    uvicorn app.main:app --reload" -ForegroundColor Green
