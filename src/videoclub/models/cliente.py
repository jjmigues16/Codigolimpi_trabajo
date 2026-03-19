"""Modelo de datos para la entidad Cliente."""

import re
from dataclasses import dataclass

from videoclub.exceptions import DatoInvalidoError


@dataclass
class Cliente:
    """Representa a un cliente registrado en el videoclub.

    Attributes:
        id: Identificador único del cliente.
        nombre: Nombre completo del cliente.
        telefono: Número de teléfono de contacto.
        email: Dirección de correo electrónico.
        activo: Indica si el cliente tiene cuenta activa en el sistema.
    """

    id: int
    nombre: str
    telefono: str
    email: str
    activo: bool = True

    def __post_init__(self) -> None:
        """Valida los campos al momento de crear la instancia."""
        self._validar_nombre()
        self._validar_telefono()
        self._validar_email()

    def _validar_nombre(self) -> None:
        """Verifica que el nombre no esté vacío."""
        if not self.nombre.strip():
            raise DatoInvalidoError("nombre", "el valor no puede estar vacío")

    def _validar_telefono(self) -> None:
        """Verifica que el teléfono tenga formato válido."""
        if not re.match(r"^\+?\d{7,15}$", self.telefono):
            raise DatoInvalidoError(
                "telefono", "debe tener entre 7 y 15 dígitos (puede iniciar con '+')"
            )

    def _validar_email(self) -> None:
        """Verifica que el email tenga formato válido."""
        if not re.match(r"^[\w\.-]+@[\w\.-]+\.\w{2,}$", self.email):
            raise DatoInvalidoError("email", f"'{self.email}' no tiene un formato válido")

    def to_dict(self) -> dict:
        """Serializa el cliente a un diccionario compatible con JSON."""
        return {
            "id": self.id,
            "nombre": self.nombre,
            "telefono": self.telefono,
            "email": self.email,
            "activo": self.activo,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Cliente":
        """Crea una instancia de Cliente a partir de un diccionario."""
        return cls(
            id=data["id"],
            nombre=data["nombre"],
            telefono=data["telefono"],
            email=data["email"],
            activo=data.get("activo", True),
        )