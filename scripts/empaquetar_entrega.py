"""Empaqueta solo los archivos de entrega; excluye claves, cuentas y cachés."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

raiz=Path(__file__).resolve().parents[1]
destino=raiz/'output/PROFINAL_U5_GRUPO_2.zip'
archivos=[]
for carpeta in ['src','tests','docs','.github','.vscode','.streamlit','scripts']:
    archivos.extend(p for p in (raiz/carpeta).rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.suffix!='.pyc')
for nombre in ['data/estudiantes.csv','README.md','requirements.txt','requirements-docs.txt','Dockerfile','docker-compose.yml','.dockerignore','.gitignore','.env.example','pytest.ini','iniciar.ps1','INICIAR.bat','output/entrega/Informe_Tecnico_EduAsistente_Grupo_2.docx']:
    archivos.append(raiz/nombre)
with ZipFile(destino,'w',ZIP_DEFLATED) as z:
    for p in sorted(set(archivos)):
        z.write(p,'EduAsistente/'+p.relative_to(raiz).as_posix())
with ZipFile(destino) as z:
    assert z.testzip() is None
    assert not any(Path(n).name=='.env' or 'usuarios.txt' in n or '.venv/' in n or n.endswith('.pdf') for n in z.namelist())
    assert any(n.endswith('.docx') for n in z.namelist())
    print(f'ZIP verificado: {len(z.namelist())} archivos; {destino.stat().st_size} bytes')
print(destino)
