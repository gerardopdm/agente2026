# Crear venv fuera del proyecto (no se sincroniza con OneDrive)
# Requiere: pyenv-win instalado y en PATH.
# Según Python Environment Manager: venv en %USERPROFILE%\.venvs\<nombre>;
# .python-version en el proyecto debe contener el nombre del venv (agente2026), no la versión de Python.

$ErrorActionPreference = "Stop"
$ProjectRoot = Split-Path -Parent $PSScriptRoot
$VenvName = "agente2026"
$VenvPath = Join-Path (Join-Path $env:USERPROFILE ".venvs") $VenvName

# Versión de Python con la que crear el venv (pyenv debe tenerla instalada: pyenv install 3.12.10)
$PythonVersionForCreation = "3.12.10"

Push-Location $ProjectRoot
try {
    Write-Host "Proyecto: $ProjectRoot"
    Write-Host "Venv (fuera de OneDrive): $VenvPath"
    Write-Host ""

    # Resolver Python con pyenv: usar versión explícita porque .python-version tiene el nombre del venv
    $pythonExe = $null
    $prevPyenvVersion = $env:PYENV_VERSION
    try {
        $env:PYENV_VERSION = $PythonVersionForCreation
        $raw = (pyenv which python 2>$null)
        if ($raw) { $pythonExe = ($raw -split "`n")[0].Trim() }
    } finally {
        if ($null -ne $prevPyenvVersion) { $env:PYENV_VERSION = $prevPyenvVersion } else { Remove-Item env:PYENV_VERSION -ErrorAction SilentlyContinue }
    }
} finally {
    Pop-Location
}

if (-not $pythonExe -or -not (Test-Path -LiteralPath $pythonExe)) {
    Write-Host "pyenv no está en PATH o no hay Python $PythonVersionForCreation instalado." -ForegroundColor Yellow
    Write-Host "Asegúrate de:"
    Write-Host "  1. Tener pyenv-win instalado (https://github.com/pyenv-win/pyenv-win)"
    Write-Host "  2. Instalar la versión: pyenv install $PythonVersionForCreation"
    Write-Host "  3. Reiniciar la terminal y volver a ejecutar este script."
    exit 1
}

Write-Host "Python (pyenv $PythonVersionForCreation): $pythonExe"

# Crear carpeta del venv si no existe
$venvDir = Split-Path $VenvPath
if (-not (Test-Path $venvDir)) {
    New-Item -ItemType Directory -Path $venvDir -Force | Out-Null
    Write-Host "Creada carpeta: $venvDir"
}

# Crear o actualizar venv con python -m venv
if (Test-Path (Join-Path $VenvPath "Scripts\python.exe")) {
    Write-Host "El venv ya existe en $VenvPath"
} else {
    Write-Host "Creando venv con python -m venv..."
    & $pythonExe -m venv $VenvPath
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
    Write-Host "Venv creado correctamente."
}

# Asegurar que .python-version tenga el nombre del venv (para activación automática en el perfil de PowerShell)
$pvPath = Join-Path $ProjectRoot ".python-version"
$pvContent = Get-Content $pvPath -Raw -ErrorAction SilentlyContinue
if ($pvContent -and ($pvContent.Trim() -ne $VenvName)) {
    Set-Content -Path $pvPath -Value $VenvName -NoNewline
    Write-Host "Actualizado .python-version a '$VenvName' (nombre del venv)."
} elseif (-not (Test-Path $pvPath)) {
    Set-Content -Path $pvPath -Value $VenvName -NoNewline
    Write-Host "Creado .python-version con '$VenvName'."
}

Write-Host ""
Write-Host "Para activar en PowerShell:"
Write-Host "  & '$VenvPath\Scripts\Activate.ps1'"
Write-Host ""
Write-Host "Interprete para VS Code/Cursor: $VenvPath\Scripts\python.exe"
