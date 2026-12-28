from __future__ import annotations

from dataclasses import dataclass
from typing import Any
from urllib.parse import urlencode

import httpx
from fastapi import HTTPException, status

from app.config import Settings


class IdentityProviderUnavailableError(RuntimeError):
    """Raised when the managed identity provider is not configured yet."""


@dataclass(frozen=True)
class ManagedIdentityClaims:
    subject: str
    email_verified: bool
    mfa_verified: bool


class ManagedIdentityProvider:
    """Backend-only adapter for the managed identity provider.

    Provider setup is intentionally gated by ARC-OQ-002. Until the required
    environment variables are present, hosted sign-in routes fail safely.
    """

    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    def _require_configured(self) -> None:
        if not self._settings.identity_provider_enabled:
            raise IdentityProviderUnavailableError("Managed identity provider is not configured.")
        required = (
            self._settings.identity_authority_url,
            self._settings.identity_client_id,
            self._settings.identity_client_secret,
            self._settings.identity_redirect_uri,
        )
        if not all(required):
            raise IdentityProviderUnavailableError("Managed identity provider is not configured.")

    def _configured_authority_url(self) -> str:
        self._require_configured()
        authority_url = self._settings.identity_authority_url
        if authority_url is None:
            raise IdentityProviderUnavailableError("Managed identity provider is not configured.")
        return authority_url

    def _configured_client_id(self) -> str:
        self._require_configured()
        client_id = self._settings.identity_client_id
        if client_id is None:
            raise IdentityProviderUnavailableError("Managed identity provider is not configured.")
        return client_id

    def _configured_client_secret(self) -> str:
        self._require_configured()
        client_secret = self._settings.identity_client_secret
        if client_secret is None:
            raise IdentityProviderUnavailableError("Managed identity provider is not configured.")
        return client_secret

    def _configured_redirect_uri(self) -> str:
        self._require_configured()
        redirect_uri = self._settings.identity_redirect_uri
        if redirect_uri is None:
            raise IdentityProviderUnavailableError("Managed identity provider is not configured.")
        return redirect_uri

    def sign_in_url(self, *, flow: str = "sign-in", state: str, nonce: str) -> str:
        authority_url = self._configured_authority_url()
        client_id = self._configured_client_id()
        redirect_uri = self._configured_redirect_uri()

        query = urlencode(
            {
                "client_id": client_id,
                "redirect_uri": redirect_uri,
                "response_type": "code",
                "scope": "openid email profile",
                "prompt": "login" if flow == "sign-in" else "select_account",
                "state": state,
                "nonce": nonce,
            }
        )
        return f"{authority_url.rstrip('/')}/authorize?{query}"

    async def exchange_callback(self, *, code: str, nonce: str) -> ManagedIdentityClaims:
        authority_url = self._configured_authority_url()
        client_id = self._configured_client_id()
        client_secret = self._configured_client_secret()
        redirect_uri = self._configured_redirect_uri()

        token_url = f"{authority_url.rstrip('/')}/token"
        payload = {
            "grant_type": "authorization_code",
            "code": code,
            "client_id": client_id,
            "client_secret": client_secret,
            "redirect_uri": redirect_uri,
        }
        try:
            async with httpx.AsyncClient(timeout=self._settings.provider_timeout_seconds) as client:
                response = await client.post(token_url, data=payload)
                response.raise_for_status()
                claims: dict[str, Any] = response.json()
        except (httpx.HTTPError, ValueError) as exc:
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail="Managed identity provider request failed.",
            ) from exc

        subject = str(claims.get("sub") or "").strip()
        if not subject:
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail="Managed identity provider returned an invalid subject.",
            )
        if str(claims.get("nonce") or "") != nonce:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Managed identity callback could not be verified.",
            )

        return ManagedIdentityClaims(
            subject=subject,
            email_verified=bool(claims.get("email_verified")),
            mfa_verified=bool(claims.get("mfa_verified") or claims.get("amr") == "mfa"),
        )


def provider_unavailable_response() -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        detail="Managed identity provider setup is pending approval.",
    )
