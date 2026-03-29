# Entorno Python en Windows (fuera de OneDrive)

El venv del proyecto se crea **fuera de la carpeta del proyecto** para que no se sincronice con OneDrive.

- **Ubicación del venv:** `%USERPROFILE%\.venvs\agente2026`  
  (ej. `C:\Users\gerardo\.venvs\agente2026`)

## Si `pyenv` no se reconoce

Tras instalar pyenv-win, el PATH se actualiza pero **la terminal que ya estaba abierta no lo recarga**. Puedes:

1. **Cerrar y volver a abrir** la terminal (o Cursor), o  
2. **Recargar el PATH en la sesión actual** (PowerShell):
   ```powershell
   $env:Path = [System.Environment]::GetEnvironmentVariable("Path","Machine") + ";" + [System.Environment]::GetEnvironmentVariable("Path","User")
   ```
   Luego comprueba: `pyenv --version`

O ejecutar el script incluido: `.\scripts\refresh-path.ps1`

## Requisitos

1. **pyenv-win** instalado y en el PATH.  
   Instalación: [pyenv-win](https://github.com/pyenv-win/pyenv-win)

2. En Windows, **pyenv-win** usa números de versión en `.python-version` (ej. `3.12.0`), no nombres de virtualenv.  
   Si tu `.python-version` tiene un nombre (p. ej. `agente2026`), para Windows puedes:
   - Crear un archivo `.python-version` con una versión instalada: `3.12.0`
   - O ejecutar en la carpeta del proyecto: `pyenv local 3.12.0`

## Crear el venv (una vez)

Desde PowerShell, en la carpeta del proyecto:

```powershell
# Asegúrate de tener la versión deseada instalada y seleccionada
pyenv install 3.12.0   # si aún no está instalada
pyenv local 3.12.0      # escribe 3.12.0 en .python-version para este proyecto

# Crear el venv fuera del proyecto
.\scripts\setup-venv-windows.ps1
```

Si la ejecución de scripts está restringida:

```powershell
Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned
.\scripts\setup-venv-windows.ps1
```

## Activar el venv en PowerShell

```powershell
& "$env:USERPROFILE\.venvs\agente2026\Scripts\Activate.ps1"
```

Al abrir la terminal integrada en VS Code/Cursor con el intérprete del proyecto seleccionado, el venv se activa solo (`python.terminal.activateEnvironment`).

## Resumen

| Dónde              | Ruta |
|--------------------|------|
| Carpeta del venv   | `%USERPROFILE%\.venvs\agente2026` |
| Python del venv    | `%USERPROFILE%\.venvs\agente2026\Scripts\python.exe` |
| Activar (PowerShell)| `& "$env:USERPROFILE\.venvs\agente2026\Scripts\Activate.ps1"` |
