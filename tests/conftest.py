import sys
from pathlib import Path
import tempfile
from uuid import uuid4

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))


def pytest_configure(config):
    """Cada ejecución usa una ruta nueva para no borrar temporales de otro usuario."""
    if config.option.basetemp is None:
        config.option.basetemp = str(
            Path(tempfile.gettempdir()) / f"eduasistente-pytest-{uuid4().hex}"
        )
