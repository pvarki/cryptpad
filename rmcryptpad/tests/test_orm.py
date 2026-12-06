"""Tests for persisted product-to-product credentials."""

import pytest

from rmcryptpad.db.product import Product


@pytest.mark.asyncio
async def test_registering_a_product_again_preserves_credentials(
    dbinstance: None,
) -> None:
    """Credential delivery may be retried by Rasenmaeher."""
    _ = dbinstance
    peer = "matrix.app-matrix.serviceaccount.identity.linkerd.cluster.local"
    created = await Product.create_or_update(certcn=peer)
    repeated = await Product.create_or_update(certcn=peer)
    assert repeated.pk == created.pk
    assert repeated.api_password == created.api_password
    assert repeated.api_username == peer
