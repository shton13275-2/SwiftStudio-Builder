"""Windows Credential Manager access for SwiftStudio GitHub credentials."""
from __future__ import annotations

import sys

SERVICE_NAME = "SwiftStudio-Builder"
ACCOUNT_NAME = "github-personal-access-token"


def _windows_keyring():
    if sys.platform != "win32":
        raise RuntimeError("GitHub credentials can only be stored by this module on Windows.")
    try:
        import keyring
    except ImportError:
        raise RuntimeError("Install the 'keyring' package to use Windows Credential Manager.") from None

    backend = keyring.get_keyring()
    backend_module = backend.__class__.__module__
    backend_name = backend.__class__.__name__
    if backend_name != "WinVaultKeyring" and not backend_module.startswith("keyring.backends.Windows"):
        raise RuntimeError(
            "The active keyring backend is not Windows Credential Manager. "
            "Refusing to store the GitHub token in an unverified backend."
        )
    return keyring


def store_github_token(token: str) -> None:
    if not isinstance(token, str) or not token.strip():
        raise ValueError("GitHub token must not be empty.")
    _windows_keyring().set_password(SERVICE_NAME, ACCOUNT_NAME, token.strip())


def load_github_token() -> str | None:
    return _windows_keyring().get_password(SERVICE_NAME, ACCOUNT_NAME)


def delete_github_token() -> None:
    keyring = _windows_keyring()
    try:
        keyring.delete_password(SERVICE_NAME, ACCOUNT_NAME)
    except Exception as exc:
        # Do not expose backend internals that might include stored data.
        if exc.__class__.__name__ not in {"PasswordDeleteError", "KeyringError"}:
            raise
