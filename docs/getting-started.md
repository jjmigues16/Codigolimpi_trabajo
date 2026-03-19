# 🚀 Primeros Pasos

## Requisitos previos

- Python 3.12 o superior
- [uv](https://docs.astral.sh/uv/) — gestor de dependencias

## Instalación

### 1. Clonar el repositorio
```bash
git clone https://github.com/jjmigues16/Codigolimpi_trabajo.git
cd Codigolimpi_trabajo
```

### 2. Sincronizar dependencias

=== "Windows"
```bash
    uv sync
```

=== "MacOS / Linux"
```bash
    uv sync
```

### 3. Verificar la instalación
```bash
uv run python main.py --help
```

Deberías ver algo como:
```
Usage: main.py [OPTIONS] COMMAND [ARGS]...

  VideoClub — Sistema de gestión de alquiler de películas.

Options:
  --help  Show this message and exit.

Commands:
  alquileres  Gestión de alquileres y devoluciones.
  clientes    Gestión de clientes registrados.
  peliculas   Gestión del catálogo de películas.
```

## Primer comando

Agrega tu primera película al catálogo:
```bash
uv run python main.py peliculas agregar \
  --titulo "Inception" \
  --genero "ciencia ficcion" \
  --anio 2010 \
  --director "Christopher Nolan" \
  --stock 3 \
  --precio 5000
```

!!! success "¡Listo!"
    El sistema creará automáticamente el archivo `data/database.json` con tu primera película.