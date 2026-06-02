param(
  [switch]$SkipSmoke
)

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent (Split-Path -Parent $PSCommandPath)
$Backend = Join-Path $Root "backend"
$Frontend = Join-Path $Root "frontend"

Write-Host "== Backend tests =="
Push-Location $Backend
try {
  & .\.venv\Scripts\python -m pytest -q
} finally {
  Pop-Location
}

Write-Host "== Frontend checks =="
Push-Location $Frontend
try {
  if ($SkipSmoke) {
    & npm run interaction-contract
    & npm run build
  } else {
    & npm run check
  }
} finally {
  Pop-Location
}

Write-Host "All checks completed."
