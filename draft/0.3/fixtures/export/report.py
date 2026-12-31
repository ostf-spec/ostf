# SPDX-License-Identifier: Apache-2.0
"""Illustrative asset selection before PDF rendering. The application supplies trusted bytes."""


def resolve_asset(name, approved):
    if name not in ("logo", "signature"):
        raise ValueError("unapproved image")
    return approved.get(name)


def export_assets(approved):
    return {name: data for name in ("logo", "signature")
            if (data := resolve_asset(name, approved)) is not None}
