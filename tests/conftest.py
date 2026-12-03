from pathlib import Path

import pytest

from vault_doctor.vault import Vault

FIXTURE_VAULT = Path(__file__).parent / "fixtures" / "vault"


@pytest.fixture
def fixture_vault_path() -> Path:
    return FIXTURE_VAULT


@pytest.fixture
def vault() -> Vault:
    return Vault.load(FIXTURE_VAULT / "notes")
