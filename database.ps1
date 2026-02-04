# Quick Database Fix for Stanbic Bank
# Run this in PowerShell

Write-Host "`n================================================================================" -ForegroundColor Cyan
Write-Host "STANBIC BANK - DATABASE FIX SCRIPT" -ForegroundColor Cyan
Write-Host "================================================================================`n" -ForegroundColor Cyan

# Get current directory
$projectRoot = Get-Location
Write-Host "Project root: $projectRoot`n" -ForegroundColor Yellow

# Create instance directory
Write-Host "Creating instance directory..." -ForegroundColor Green
$instanceDir = Join-Path $projectRoot "instance"
if (!(Test-Path $instanceDir)) {
    New-Item -ItemType Directory -Path $instanceDir -Force | Out-Null
    Write-Host "✅ Created: $instanceDir" -ForegroundColor Green
} else {
    Write-Host "✅ Already exists: $instanceDir" -ForegroundColor Green
}

# Create other necessary directories
$directories = @("logs", "uploads", "static/uploads")
Write-Host "`nCreating additional directories..." -ForegroundColor Green

foreach ($dir in $directories) {
    $fullPath = Join-Path $projectRoot $dir
    if (!(Test-Path $fullPath)) {
        New-Item -ItemType Directory -Path $fullPath -Force | Out-Null
        Write-Host "✅ Created: $dir/" -ForegroundColor Green
    } else {
        Write-Host "✅ Exists: $dir/" -ForegroundColor Green
    }
}

Write-Host "`n================================================================================" -ForegroundColor Cyan
Write-Host "✅ DATABASE FIX COMPLETE!" -ForegroundColor Green
Write-Host "================================================================================`n" -ForegroundColor Cyan

Write-Host "📋 NEXT STEPS:" -ForegroundColor Yellow
Write-Host "   1. Wait 1-2 minutes for Gemini API quota to reset" -ForegroundColor White
Write-Host "   2. OR get new API key: https://aistudio.google.com/apikey" -ForegroundColor White
Write-Host "   3. Run: python app.py`n" -ForegroundColor White

Write-Host "Press any key to continue..." -ForegroundColor Cyan
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")