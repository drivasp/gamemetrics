"""Interfaz adapter para proveedores OAuth 2.0 Authorization Code."""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class OAuthProfile:
    provider_id: str
    email: str | None
    email_verified: bool
    name: str | None
    avatar: str | None


class OAuthProvider(ABC):
    name: str

    @abstractmethod
    def is_configured(self) -> bool:
        """True si todas las variables de entorno requeridas están presentes."""

    @abstractmethod
    def authorization_url(self, state: str) -> str:
        """URL a la que redirigir al usuario para iniciar el consent screen."""

    @abstractmethod
    async def exchange_code(self, code: str) -> str:
        """Intercambia el authorization code por un access_token."""

    @abstractmethod
    async def fetch_profile(self, access_token: str) -> OAuthProfile:
        """Obtiene el perfil (email, nombre, avatar) del usuario autenticado."""
