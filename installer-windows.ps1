# Installe Quisuisje pour l'utilisateur courant (Windows 10 et 11).
# Usage (PowerShell, sans droits administrateur) :
#   powershell -ExecutionPolicy Bypass -File installer-windows.ps1 [surnom]
param([string]$Surnom = "")
$ErrorActionPreference = "Stop"
$Source = Split-Path -Parent $MyInvocation.MyCommand.Path
$Dest = Join-Path $env:LOCALAPPDATA "Quisuisje"

# Python sans console (pythonw.exe) : lanceur « py » d'abord, sinon python.exe du PATH.
$Python = $null
try { $Python = (& py -3 -c "import sys; print(sys.executable)" 2>$null) } catch { }
if (-not $Python) {
    $cmd = Get-Command python.exe -ErrorAction SilentlyContinue | Where-Object { $_.Source -notlike "*WindowsApps*" } | Select-Object -First 1
    if ($cmd) { $Python = $cmd.Source }
}
if (-not $Python) {
    Write-Host "Python est introuvable. Installez-le avec : winget install -e --id Python.Python.3.12" -ForegroundColor Red
    exit 1
}
$Pythonw = Join-Path (Split-Path -Parent $Python) "pythonw.exe"
if (-not (Test-Path $Pythonw)) { $Pythonw = $Python }
$TkOk = $false
try { & $Python -c "import tkinter" 2>$null; $TkOk = ($LASTEXITCODE -eq 0) } catch { $TkOk = $false }
if (-not $TkOk) {
    Write-Host "Tkinter manque : réinstallez Python en cochant « tcl/tk and IDLE »." -ForegroundColor Red
    exit 1
}

New-Item -ItemType Directory -Force -Path $Dest | Out-Null
Copy-Item (Join-Path $Source "quisuisje.py") $Dest -Force
foreach ($f in "quisuisje.png", "quisuisje-fenetre.gif", "quisuisje.ico") {
    Copy-Item (Join-Path $Source "assets\$f") $Dest -Force
}
if ($Surnom) { Set-Content -Path (Join-Path $Dest "surnom.txt") -Value $Surnom -Encoding UTF8 }

$Shell = New-Object -ComObject WScript.Shell
$Menu = Join-Path ([Environment]::GetFolderPath("Programs")) "Qui suis-je.lnk"
$Bureau = Join-Path ([Environment]::GetFolderPath("Desktop")) "Qui suis-je.lnk"
foreach ($Lien in $Menu, $Bureau) {
    $Raccourci = $Shell.CreateShortcut($Lien)
    $Raccourci.TargetPath = $Pythonw
    $Raccourci.Arguments = '"' + (Join-Path $Dest "quisuisje.py") + '"'
    $Raccourci.WorkingDirectory = $Dest
    $Raccourci.IconLocation = (Join-Path $Dest "quisuisje.ico")
    $Raccourci.Description = "Nom de cet ordinateur et adresse IP"
    $Raccourci.Save()
}
Write-Host "Quisuisje installé dans $Dest" -ForegroundColor Green
Write-Host "Raccourcis créés dans le menu Démarrer et sur le Bureau (« Qui suis-je »)."
