"""A call that names one tier records a decision for that tier only.

Setting only tier 2 on a device where nobody has decided used to store tier 1 as
well: at its starting value (on), with ``accepted_at`` and the policy version, so
the OS gate sent tier 1 data although tier 1 was never chosen. A tier that is
not named and has no recorded decision is now stored as not given (off, no
``accepted_at``); a tier that WAS decided keeps its decision.
"""

from __future__ import annotations

import pytest

from greenautarky_telemetry import (
    DOMAIN,
    STORAGE_KEY,
    TIER_1,
    TIER_2,
    async_clear_preferences,
    async_set_preferences,
    async_setup,
)

pytestmark = pytest.mark.asyncio


async def _fresh(hass):
    assert await async_setup(hass, {})


async def test_naming_only_tier2_does_not_decide_tier1(hass, hass_storage):
    await _fresh(hass)
    record = await async_set_preferences(hass, tier2=True)
    await hass.async_block_till_done()
    stored = hass_storage[STORAGE_KEY]["data"]["tiers"]
    assert stored[TIER_1]["value"] is False, "tier 1 was switched on without being chosen"
    assert stored[TIER_1]["accepted_at"] is None
    assert stored[TIER_1]["policy_version"] is None
    assert record["tiers"][TIER_2]["value"] is True and record["tiers"][TIER_2]["accepted_at"]


async def test_naming_only_tier1_does_not_decide_tier2(hass):
    await _fresh(hass)
    record = await async_set_preferences(hass, tier1=True)
    assert record["tiers"][TIER_2]["value"] is False
    assert record["tiers"][TIER_2]["accepted_at"] is None


async def test_the_legacy_alias_counts_as_naming(hass):
    await _fresh(hass)
    record = await async_set_preferences(hass, metrics=True)
    assert record["tiers"][TIER_1]["value"] is False
    assert record["tiers"][TIER_1]["accepted_at"] is None


async def test_after_a_reset_a_partial_set_does_not_decide_the_other_tier(hass):
    await _fresh(hass)
    await async_set_preferences(hass, tier1=True, tier2=True)
    await async_clear_preferences(hass)
    record = await async_set_preferences(hass, tier2=True)
    assert record["tiers"][TIER_1]["value"] is False
    assert record["tiers"][TIER_1]["accepted_at"] is None


async def test_an_earlier_decision_on_the_other_tier_is_kept(hass):
    """Must-pass: a decided tier keeps value AND its own acceptance time."""
    await _fresh(hass)
    first = await async_set_preferences(hass, tier1=True, tier2=False)
    when = "2026-01-01T00:00:00Z"  # an older decision, so a re-stamp is visible
    first["tiers"][TIER_1]["accepted_at"] = when
    record = await async_set_preferences(hass, tier2=True)
    assert record["tiers"][TIER_1]["value"] is True
    assert record["tiers"][TIER_1]["accepted_at"] == when


async def test_naming_both_still_records_both(hass):
    """Must-pass: the wizard sends both; nothing changes for it."""
    await _fresh(hass)
    record = await async_set_preferences(hass, error_logs=True, metrics=False)
    for tier, value in ((TIER_1, True), (TIER_2, False)):
        assert record["tiers"][tier]["value"] is value
        assert record["tiers"][tier]["accepted_at"] is not None
    assert hass.data[DOMAIN]["preferences"] is record
