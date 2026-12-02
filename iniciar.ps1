$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
$pythonProyecto = Join-Path $PSScriptRoot '.venv/Scripts/python.exe'
if (-not (Test-Path -LiteralPath $pythonProyecto)) {
    python -m venv .venv
    if ($LASTEXITCODE -ne 0) { throw 'No se pudo crear el entorno. Instala Python 3.12 o superior.' }
}
& $pythonProyecto -c "import importlib.util, sys; sys.exit(0 if all(importlib.util.find_spec(x) for x in ['streamlit', 'pandas', 'openai', 'dotenv']) else 1)"
if ($LASTEXITCODE -ne 0) {
    & $pythonProyecto -m pip install -r requirements.txt
    if ($LASTEXITCODE -ne 0) { throw 'No se pudieron instalar las dependencias. Revisa tu conexión.' }
}
& $pythonProyecto -m streamlit run src/eduasistente/app.py --server.address=127.0.0.1
