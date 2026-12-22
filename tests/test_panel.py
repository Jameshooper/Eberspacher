"""The sidebar control panel: what it is given, what it may call, and when it is shown."""
from __future__ import annotations

import hashlib
import re
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from homeassistant.helpers import entity_registry as er

from custom_components.eberspaecher import panel
from custom_components.eberspaecher.const import DOMAIN

from .conftest import IMEI
from .test_integration import open_options, setup

WWW = Path(panel.__file__).parent / "www"
SCRIPT = (WWW / "eberspaecher-hud.js").read_text(encoding="utf-8")


@pytest.fixture
def frontend(hass):
    """Pretend the front end is loaded, and record what the panel asks of it."""
    hass.http = MagicMock()
    hass.http.async_register_static_paths = AsyncMock()
    hass.config.components.add("frontend")
    with (
        patch("homeassistant.components.panel_custom.async_register_panel", new=AsyncMock()) as add,
        patch("homeassistant.components.frontend.async_remove_panel") as remove,
    ):
        hass.data.setdefault("frontend_panels", {})
        yield add, remove


async def test_panel_is_added_with_the_entities_it_may_use(hass, entry, cloud, frontend):
    add, _ = frontend
    await setup(hass, entry)
    add.assert_awaited_once()
    kwargs = add.await_args.kwargs
    assert kwargs["frontend_url_path"] == "eberspaecher"
    assert kwargs["webcomponent_name"] == "eberspaecher-hud"
    assert kwargs["module_url"].startswith("/eberspaecher_static/eberspaecher-hud.js?v=")
    assert kwargs["require_admin"] is False
    registry = er.async_get(hass)
    entities = kwargs["config"]["entities"]
    assert entities["heating"] == registry.async_get_entity_id("switch", DOMAIN, f"{IMEI}_1_heating")
    assert entities["schedule"] == registry.async_get_entity_id("switch", DOMAIN, f"{IMEI}_schedule")
    assert entities["ready_once"].startswith("datetime.")
    assert entities["request_temperature"].startswith("button.")
    assert kwargs["config"]["car"] == {}
    hass.http.async_register_static_paths.assert_awaited_once()


async def test_panel_needs_the_front_end(hass, entry, cloud):
    """On a Home Assistant without the front end the integration still sets up."""
    await setup(hass, entry)
    assert entry.state.name == "LOADED"


async def test_car_sensors_are_passed_on_only_when_chosen_and_valid(hass, entry, cloud, frontend):
    add, _ = frontend
    hass.config_entries.async_update_entry(
        entry,
        options={
            "hud_ev": "sensor.car_battery",
            "hud_fuel": "switch.not_a_sensor",
            "hud_odometer": "sensor.car_odometer",
            "hud_ev_range": 5,
        },
    )
    await setup(hass, entry)
    assert add.await_args.kwargs["config"]["car"] == {
        "ev": "sensor.car_battery",
        "odometer": "sensor.car_odometer",
    }


async def test_panel_can_be_turned_off_and_back_on(hass, entry, cloud, frontend):
    add, remove = frontend
    await setup(hass, entry)
    assert add.await_count == 1
    hass.data["frontend_panels"]["eberspaecher"] = object()
    flow = await open_options(hass, entry, "hud")
    await hass.config_entries.options.async_configure(flow["flow_id"], {"hud_enabled": False})
    await hass.async_block_till_done()
    remove.assert_called_with(hass, "eberspaecher")
    assert add.await_count == 1
    flow = await open_options(hass, entry, "hud")
    await hass.config_entries.options.async_configure(flow["flow_id"], {"hud_enabled": True})
    await hass.async_block_till_done()
    assert add.await_count == 2


async def test_panel_options_are_saved_and_cleared(hass, entry, cloud):
    await setup(hass, entry)
    flow = await open_options(hass, entry, "hud")
    await hass.config_entries.options.async_configure(
        flow["flow_id"], {"hud_enabled": True, "hud_ev": "sensor.car_battery"}
    )
    assert entry.options["hud_ev"] == "sensor.car_battery"
    flow = await open_options(hass, entry, "hud")
    await hass.config_entries.options.async_configure(flow["flow_id"], {"hud_enabled": True})
    assert entry.options["hud_ev"] is None


async def test_panel_is_removed_when_the_integration_unloads(hass, entry, cloud, frontend):
    _, remove = frontend
    await setup(hass, entry)
    hass.data["frontend_panels"]["eberspaecher"] = object()
    await hass.config_entries.async_unload(entry.entry_id)
    remove.assert_called_with(hass, "eberspaecher")


# --- the page itself --------------------------------------------------------


def test_the_page_calls_only_its_own_kind_of_service():
    """The page may press, switch, set a number, set a date and time and choose the car
    wash, nothing else."""
    calls = re.findall(r'call\("(\w+)", (.+?), \{', SCRIPT)
    assert calls
    assert {d for d, _ in calls} <= {"switch", "number", "button", "datetime", "time", "select"}
    services = {s for _, expr in calls for s in re.findall(r'"(\w+)"', expr)}
    assert services <= {"turn_on", "turn_off", "set_value", "press", "select_option"}
    assert SCRIPT.count("callService(") == 1  # one place, so every call goes the same way


@pytest.mark.parametrize("word", ["XMLHttpRequest", "eval(", "localStorage", "document.cookie", "WebSocket", "sendBeacon"])
def test_the_page_makes_no_requests_of_its_own(word):
    assert word not in SCRIPT


def test_the_only_file_the_page_fetches_is_its_own_stylesheet():
    assert re.findall(r"fetch\((.+?)\),$", SCRIPT, re.M) == ['local("home.css", n)']
    assert "const local = (file, n) => new URL(`./${file}" in SCRIPT
    assert SCRIPT.count("fetch") == 1


def test_values_from_home_assistant_never_go_into_html():
    """State text reaches the page through textContent, never innerHTML."""
    assert [m for m in re.findall(r"innerHTML\s*=\s*([^;]+);", SCRIPT)] == [
        "`<style>${HOME_CSS}${STYLE}</style>${HTML}`",
        "night ? NIGHT : DAY",
    ]


def test_the_page_files_exist():
    assert (WWW / "car.webp").is_file()
    assert "/eberspaecher_static/car.webp" in SCRIPT
    assert (WWW / "apple-touch-icon.png").is_file()
    assert "/eberspaecher_static/apple-touch-icon.png" in SCRIPT


def test_the_home_screen_shortcut_starts_at_the_panel():
    """The manifest the page swaps in starts at the panel, not at Home Assistant's default view."""
    import json
    manifest = json.loads((WWW / "manifest.json").read_text())
    assert manifest["start_url"] == "/eberspaecher" == f"/{panel.PANEL_PATH}"
    assert manifest["display"] == "standalone" and manifest["name"] == "Optima"
    assert "/eberspaecher_static/manifest.json" in SCRIPT
    icon = manifest["icons"][0]["src"]
    assert (WWW / icon.rsplit("/", 1)[1]).is_file()


def test_launcher_page_opens_the_panel_from_the_home_screen():
    """A home-screen shortcut made from app.html forwards to the panel and carries no data."""
    page = (WWW / "app.html").read_text()
    assert f'location.replace("/{panel.PANEL_PATH}")' in page
    assert "apple-mobile-web-app-capable" in page and "apple-touch-icon" in page
    for banned in ("fetch(", "XMLHttpRequest", "eval(", "localStorage", "WebSocket"):
        assert banned not in page


def test_launcher_page_has_its_own_standalone_manifest():
    import json

    page = (WWW / "app.html").read_text()
    assert "/eberspaecher_static/app.webmanifest" in page
    m = json.loads((WWW / "app.webmanifest").read_text())
    assert m["display"] == "standalone" and m["start_url"] == "/eberspaecher_static/app.html"


# --- the Boss Gloss car wash card ---------------------------------------------


async def test_no_car_wash_card_without_boss_gloss(hass, entry, cloud, frontend):
    add, _ = frontend
    await setup(hass, entry)
    assert add.await_args.kwargs["config"]["wash"] == {}


async def test_car_wash_card_gets_the_boss_gloss_entities(hass, entry, cloud, frontend):
    """The Boss Gloss integration's entities are found by unique id, also when it is
    installed after this one, and nothing else of it is passed on."""
    add, _ = frontend
    await setup(hass, entry)
    registry = er.async_get(hass)
    made = {
        key: registry.async_get_or_create(domain, "bossgloss", f"53201{suffix}").entity_id
        for key, (domain, suffix) in panel.WASH_ENTITIES.items()
    }
    registry.async_get_or_create("sensor", "bossgloss", "53201_something_else")
    registry.async_get_or_create("sensor", "other", "53201_plan")
    await hass.async_block_till_done()
    assert add.await_args.kwargs["config"]["wash"] == made


def test_the_car_wash_card_opens_only_boss_gloss():
    assert r"^https:\/\/oma\.bossgloss\.fi(\/\d+)?$" in SCRIPT
    assert 'rel="noopener noreferrer"' in SCRIPT


def test_the_shared_style_is_the_agreed_copy():
    """home.css comes from the koti repo: change it there first, then here with its checksum."""
    assert hashlib.sha256((WWW / "home.css").read_bytes()).hexdigest() == "34938ac61c3ca35154151a8bdaf5f1ec7c86387cfbc06828973e93fff4cc8a4b"


def test_text_is_readable_and_switches_work_from_a_keyboard():
    sizes = [int(n) for n in re.findall(r"font-size: (\d+)px", SCRIPT)]
    assert min(sizes) >= 12
    assert '<div class="sw"' not in SCRIPT
    assert SCRIPT.count('class="k-switch" role="switch" aria-labelledby=') == 3


def test_the_optima_name_is_only_used_on_its_own_page():
    """Inside Koti, adding to the home screen must save Koti."""
    assert 'if (window.location.pathname.startsWith("/eberspaecher")) this._brand();' in SCRIPT


def test_no_text_is_defined_twice():
    block = SCRIPT[SCRIPT.index("const TEXT = {"):SCRIPT.index("const HL =")]
    for language in re.split(r"(?m)^  \w\w: \{", block)[1:]:
        keys = re.findall(r"(\w+): \"", language)
        assert len(keys) == len(set(keys)), sorted({k for k in keys if keys.count(k) > 1})


def test_page_is_registered_as_soon_as_its_file_has_loaded():
    """Home Assistant does not wait for a top-level await: a page not yet registered then stays blank."""
    script = (WWW / "eberspaecher-hud.js").read_text(encoding="utf-8")
    assert not [line for line in script.splitlines() if re.match(r"(?:(?:const|let|var|export)\b.*=\s*)?await\b", line)]
    # the one background load, which tries again when the phone has no connection
    assert "(async () => {\n  for (let n = 0; !HOME_CSS; n++) {" in script


def test_charge_and_fuel_circles_sit_beside_the_name_above_the_photo():
    page = SCRIPT[SCRIPT.index("const HTML = `") :]
    head = page[page.index('<h1 class="k-title">Optima</h1>') : page.index('id="frame"')]
    assert 'id="evRing"' in head and 'id="fuelRing"' in head
    assert "${n * 3.6}deg" in SCRIPT  # 100 % is the whole circle
