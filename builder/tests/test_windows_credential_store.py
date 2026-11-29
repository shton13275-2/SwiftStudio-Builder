import sys
import types
import unittest
from unittest.mock import Mock, patch

from builder.windows_ide import credential_store


class CredentialStoreTests(unittest.TestCase):
    def test_refuses_non_windows_platform(self):
        with patch.object(credential_store.sys, "platform", "linux"):
            with self.assertRaisesRegex(RuntimeError, "only be stored"):
                credential_store.load_github_token()

    def test_refuses_unverified_backend(self):
        fake_keyring = types.SimpleNamespace(get_keyring=lambda: object())
        with patch.object(credential_store.sys, "platform", "win32"):
            with patch.dict(sys.modules, {"keyring": fake_keyring}):
                with self.assertRaisesRegex(RuntimeError, "not Windows Credential Manager"):
                    credential_store.store_github_token("test-token")

    def test_stores_token_only_through_windows_vault_backend(self):
        backend = type("WinVaultKeyring", (), {})()
        fake_keyring = types.SimpleNamespace(
            get_keyring=lambda: backend,
            set_password=Mock(),
            get_password=Mock(return_value="saved-token"),
            delete_password=Mock(),
        )
        with patch.object(credential_store.sys, "platform", "win32"):
            with patch.dict(sys.modules, {"keyring": fake_keyring}):
                credential_store.store_github_token("  sample-token  ")
                fake_keyring.set_password.assert_called_once_with(
                    credential_store.SERVICE_NAME,
                    credential_store.ACCOUNT_NAME,
                    "sample-token",
                )
                self.assertEqual(credential_store.load_github_token(), "saved-token")
                credential_store.delete_github_token()
                fake_keyring.delete_password.assert_called_once_with(
                    credential_store.SERVICE_NAME,
                    credential_store.ACCOUNT_NAME,
                )

    def test_rejects_empty_token(self):
        with self.assertRaises(ValueError):
            credential_store.store_github_token("  ")


if __name__ == "__main__":
    unittest.main()
