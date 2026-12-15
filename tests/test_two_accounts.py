"""Two EasyStart accounts share the one sidebar panel."""
from __future__ import annotations

from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.eberspaecher.const import DOMAIN

from .test_integration import setup
from .test_panel import frontend  # noqa: F401 - fixture


async def test_the_panel_stays_for_the_account_that_is_still_loaded(
    hass, entry, cloud, frontend  # noqa: F811
):
    add, remove = frontend
    second = MockConfigEntry(
        domain=DOMAIN, unique_id="b@example.com", title="b@example.com",
        data={"email": "b@example.com", "password": "not-a-real-password"},
    )
    second.add_to_hass(hass)
    await setup(hass, entry)  # sets up both accounts
    assert second.state.name == "LOADED"
    hass.data["frontend_panels"]["eberspaecher"] = object()  # the panel is shown
    adds = add.await_count

    assert await hass.config_entries.async_unload(second.entry_id)
    await hass.async_block_till_done()

    assert entry.state.name == "LOADED"
    assert remove.called
    assert add.await_count == adds + 1  # put back for the first account


async def test_the_panel_goes_when_the_last_account_unloads(hass, entry, cloud, frontend):  # noqa: F811
    add, remove = frontend
    await setup(hass, entry)
    hass.data["frontend_panels"]["eberspaecher"] = object()
    adds = add.await_count
    assert await hass.config_entries.async_unload(entry.entry_id)
    await hass.async_block_till_done()
    assert remove.called
    assert add.await_count == adds
