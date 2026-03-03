"""Fixtures compartidas para las pruebas del sistema de alquiler de películas."""

import json
import pytest
from pathlib import Path


@pytest.fixture
def db_path(tmp_path: Path) -> Path:
    """Provee una ruta temporal a un archivo JSON vacío para cada test.

    Args:
        tmp_path: Directorio temporal proporcionado automáticamente por pytest.

    Returns:
        Ruta al archivo database.json temporal.
    """
    ruta = tmp_path / "database.json"
    ruta.write_text(
        json.dumps({"peliculas": [], "clientes": [], "alquileres": []}),
        encoding="utf-8",
    )
    return ruta