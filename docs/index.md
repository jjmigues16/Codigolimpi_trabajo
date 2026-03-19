# 🎬 VideoClub — Sistema de Alquiler de Películas

Bienvenido a la documentación oficial de **VideoClub**, un sistema de gestión de alquiler de películas desarrollado en Python con una interfaz de línea de comandos (CLI).

## ¿Qué es VideoClub?

VideoClub es una aplicación CLI que permite gestionar de forma completa el ciclo de vida de un videoclub:

- 🎬 **Películas** — agregar, listar, buscar, actualizar y eliminar del catálogo
- 👤 **Clientes** — registrar y administrar clientes del videoclub
- 📼 **Alquileres** — crear alquileres, registrar devoluciones y consultar historial

## Características principales

!!! tip "Código limpio"
    El proyecto aplica principios de código limpio: separación por capas, responsabilidad única y complejidad ciclomática A.

!!! info "Persistencia JSON"
    Todos los datos se almacenan en un archivo `database.json` que se crea automáticamente.

!!! success "Validaciones automáticas"
    Cada entidad valida sus datos en el momento de creación usando `__post_init__`.

## Arquitectura general
```mermaid
flowchart LR
    CLI --> Services
    Services --> Storage
    Storage --> JSON
    Services --> Models
```

## Tecnologías

- **Python 3.12+**
- **Typer** — interfaz CLI
- **Rich** — salida visual en terminal
- **MkDocs Material** — documentación
- **Radon** — análisis de complejidad
- **pytest** — pruebas automatizadas