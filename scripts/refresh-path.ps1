# Recarga el PATH (Machine + User) en esta sesión de PowerShell.
# Útil cuando acabas de instalar pyenv-win y la terminal no reconoce "pyenv".

$env:Path = [System.Environment]::GetEnvironmentVariable("Path","Machine") + ";" + [System.Environment]::GetEnvironmentVariable("Path","User")
Write-Host "PATH recargado. Prueba: pyenv --version"
