<#  build-windows.ps1 — Quisuisje pour Windows : exécutable autonome (Python inclus).

Usage (PowerShell, à la racine du dépôt, sans droits administrateur) :
  powershell -ExecutionPolicy Bypass -File build-windows.ps1

Prérequis : Python 3.12 ou 3.13 de python.org (ou winget install -e --id Python.Python.3.12),
avec Tcl/Tk (coché par défaut).
Résultat : releases\Quisuisje-<version>-Windows-x86_64.zip (+ fichier .sha256)
#>
[CmdletBinding()]
param([switch]$KeepBuildDirs)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"
function Info($m) { Write-Host "[INFO]  $m" }
function Ok($m)   { Write-Host "[OK]    $m" -ForegroundColor Green }
function Fail($m) { Write-Host "[ERREUR] $m" -ForegroundColor Red; exit 1 }

$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $Root
$Script  = Join-Path $Root "quisuisje.py"
$Icone   = Join-Path $Root "assets\quisuisje.ico"
if (!(Test-Path $Script)) { Fail "quisuisje.py introuvable à la racine du dépôt." }
if (!(Test-Path $Icone))  { Fail "assets\quisuisje.ico introuvable." }

$Version = (Select-String -Path $Script -Pattern '^VERSION = "(.+)"').Matches[0].Groups[1].Value
$Nom     = "Quisuisje-$Version-Windows-x86_64"
Info "Build Windows - Quisuisje $Version"

# --- Python (lanceur py d'abord, en évitant l'alias du Microsoft Store)
$Python = $null
foreach ($v in "-3.13", "-3.12", "-3") {
  try { $p = (& py $v -c "import sys; print(sys.executable)" 2>$null); if ($p) { $Python = $p; break } } catch { }
}
if (-not $Python) {
  $c = Get-Command python.exe -ErrorAction SilentlyContinue | Where-Object { $_.Source -notlike "*WindowsApps*" } | Select-Object -First 1
  if ($c) { $Python = $c.Source }
}
if (-not $Python) { Fail "Python introuvable. Installez-le : winget install -e --id Python.Python.3.12" }
$TkOk = $false
try { & $Python -c "import tkinter" 2>$null; $TkOk = ($LASTEXITCODE -eq 0) } catch { }
if (-not $TkOk) { Fail "Tkinter manque dans $Python (réinstallez Python avec « tcl/tk and IDLE »)." }
Info "Python : $Python"

# --- Environnement de build isolé
$Venv   = Join-Path $Root ".venv-build-windows"
$VenvPy = Join-Path $Venv "Scripts\python.exe"
if (!(Test-Path $VenvPy)) {
  Info "Création de l'environnement .venv-build-windows..."
  & $Python -m venv $Venv
  if (!(Test-Path $VenvPy)) { Fail "Échec de création de l'environnement." }
}
& $VenvPy -m pip install --quiet --upgrade pip | Out-Host
& $VenvPy -m pip install --quiet "pyinstaller==6.22.3" | Out-Host
Ok "PyInstaller prêt."

# --- Nettoyage
if (-not $KeepBuildDirs) {
  Remove-Item -Recurse -Force (Join-Path $Root "build"), (Join-Path $Root "dist") -ErrorAction SilentlyContinue
  Remove-Item -Force (Join-Path $Root "Quisuisje.spec") -ErrorAction SilentlyContinue
}

# --- Build : un seul .exe, sans console
Info "PyInstaller..."
& $VenvPy -m PyInstaller --clean --noconfirm --onefile --windowed `
  --name Quisuisje `
  --icon "$Icone" `
  --add-data "assets;assets" `
  "$Script" | Out-Host
$Exe = Join-Path $Root "dist\Quisuisje.exe"
if (!(Test-Path $Exe)) { Fail "dist\Quisuisje.exe introuvable après PyInstaller." }
Ok "Exécutable : $Exe ($([math]::Round((Get-Item $Exe).Length / 1MB, 1)) Mo)"

# --- Zip de release + empreinte
$Out = Join-Path $Root "releases"
New-Item -ItemType Directory -Force -Path $Out | Out-Null
$Zip = Join-Path $Out "$Nom.zip"
Remove-Item -Force $Zip, "$Zip.sha256" -ErrorAction SilentlyContinue
Compress-Archive -Path $Exe -DestinationPath $Zip -Force
$Hash = (Get-FileHash -Algorithm SHA256 -Path $Zip).Hash.ToLower()
"$Hash  $Nom.zip" | Set-Content -Encoding ASCII -Path "$Zip.sha256"
Ok "Zip : $Zip"
Ok "SHA-256 : $Hash"
