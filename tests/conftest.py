import sys
from pathlib import Path
import tempfile
from uuid import uuid4
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))


@pytest.fixture(autouse=True)
def aislar_api(monkeypatch):
    """Las pruebas nunca utilizan credenciales locales ni consumen API real."""
    for variable in ("AI_PROVIDER", "GEMINI_API_KEY", "GEMINI_MODEL", "OPENAI_API_KEY", "OPENAI_MODEL"):
        monkeypatch.delenv(variable, raising=False)


def pytest_configure(config):
    """Cada ejecución usa una ruta nueva para no borrar temporales de otro usuario."""
    if config.option.basetemp is None:
        config.option.basetemp = str(
            Path(tempfile.gettempdir()) / f"eduasistente-pytest-{uuid4().hex}"
        )
