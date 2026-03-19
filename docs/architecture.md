# 🏗️ Arquitectura

## Estructura del proyecto
```
Codigolimpi_trabajo/
├── main.py                  # Punto de entrada
├── pyproject.toml           # Configuración del proyecto
├── data/
│   └── database.json        # Base de datos JSON
├── src/
│   └── videoclub/
│       ├── cli.py           # Capa de presentación (CLI)
│       ├── services.py      # Capa de lógica de negocio
│       ├── storage.py       # Capa de persistencia
│       ├── exceptions.py    # Excepciones personalizadas
│       └── models/
│           ├── pelicula.py  # Modelo Película
│           ├── cliente.py   # Modelo Cliente
│           ├── alquiler.py  # Modelo Alquiler
│           └── base_datos.py# Contenedor raíz
└── tests/
    ├── test_peliculas.py
    ├── test_clientes.py
    └── test_alquileres.py
```

## Separación por capas
```mermaid
flowchart TD
    A[Usuario] --> B[CLI - cli.py]
    B --> C[Services - services.py]
    C --> D[Storage - storage.py]
    C --> E[Models - models/]
    D --> F[(database.json)]
```

!!! info "Principio de responsabilidad única"
    Cada capa tiene una única responsabilidad y no puede saltarse capas.

## Descripción de cada capa

### CLI (`cli.py`)
Maneja la interacción con el usuario usando **Typer** y **Rich**. No contiene lógica de negocio — solo recibe parámetros, llama a los servicios y muestra resultados.

### Services (`services.py`)
Contiene toda la lógica de negocio: validaciones, reglas del dominio y coordinación entre modelos y storage. Es la única capa que puede acceder al storage.

### Storage (`storage.py`)
Única capa autorizada para leer y escribir el archivo JSON. Maneja la serialización y deserialización de los modelos.

### Models (`models/`)
Entidades del dominio implementadas como **dataclasses**. Incluyen validaciones automáticas mediante `__post_init__` y métodos de serialización `to_dict()` / `from_dict()`.

## Principios de código limpio aplicados

!!! success "Complejidad ciclomática A"
    Todas las funciones tienen complejidad A medida con **Radon**.

!!! success "src layout"
    El código fuente está organizado bajo `src/videoclub/` siguiendo el patrón src layout de Python.

!!! success "Dataclasses con validaciones"
    Los modelos usan `@dataclass` con validaciones en `__post_init__` y métodos privados auxiliares.

!!! success "Separación de responsabilidades"
    Cada módulo tiene una única responsabilidad clara y bien definida.