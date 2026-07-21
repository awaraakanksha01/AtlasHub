import pytest
from pydantic import ValidationError

from mongoforge.domain.models import DocumentCreate


def test_document_requires_normalized_tenant_id() -> None:
    with pytest.raises(ValidationError):
        DocumentCreate(tenant_id="ACME INC", title="Title", content="Content")


def test_document_accepts_valid_payload() -> None:
    model = DocumentCreate(
        tenant_id="acme",
        title="Driver monitoring",
        content="Observe command and pool events.",
        tags=["mongodb", "python"],
    )
    assert model.tenant_id == "acme"
