"""The read-only Boss Gloss car wash link: signing in, the entities, choosing a car wash."""
from __future__ import annotations

from homeassistant.config_entries import ConfigEntryState
from homeassistant.helpers import entity_registry as er

from custom_components.eberspaecher.bossgloss import API_URL
from custom_components.eberspaecher.const import DOMAIN
from custom_components.eberspaecher.diagnostics import async_get_config_entry_diagnostics

from .conftest import IMEI
from .test_integration import open_options, setup

BG_EMAIL = "wash@example.com"
BG_PASSWORD = "not-a-real-bg-password"
CUSTOMER = "53201"
TOKEN = "bg-token-1"

STORES = [
    {"store_number": 3, "store_name": "Tampere Lielahti", "is_open": True, "opening_time": "06:00:00",
     "closing_time": "22:00:00", "address": "Testikatu 1"},
    {"store_number": 7, "store_name": "Espoo Iso Omena", "is_open": False},
    {"store_number": 9, "store_name": "Vantaa", "temporarily_closed": True},
]
SUBSCRIPTIONS = [
    {"id": 1, "subscription_status": "expired", "plan": {"id": "OLD", "price": 10}},
    {"id": 2, "subscription_status": "active", "store": 3, "vehicle_make": "Opel", "vehicle_model": "Astra",
     "plan": {"id": "The Wash", "price": 39.9, "billing_interval": "month", "billing_interval_length": 1}},
]
WASHES = [
    {"started_wash_at": "2026-12-01T08:00:00+02:00", "lane": 1, "plan_id": "The Wash", "store_number": 7},
    {"started_wash_at": "2026-12-04T17:30:00+02:00", "lane": 2, "plan_id": "The Wash", "store_number": 3},
]

PLAN = "sensor.van_car_wash_plan"
LAST = "sensor.van_last_car_wash"
OPEN = "sensor.van_car_wash_open"
SELECT = "select.van_car_wash"


def boss_gloss(mock, *, sign_in_status=200, customers=None):
    mock.post(f"{API_URL}/auth/sign-in/email", status=sign_in_status, json={"user": {}},
              headers={"set-auth-token": TOKEN})
    mock.get(f"{API_URL}/public/customers", json={"customers": customers or [{"id": int(CUSTOMER)}]})
    mock.get(f"{API_URL}/public/customers/{CUSTOMER}/subscriptions", json={"subscriptions": SUBSCRIPTIONS})
    mock.get(f"{API_URL}/public/customers/{CUSTOMER}/washes", json={"washes": WASHES, "has_more": False})
    mock.get(f"{API_URL}/public/stores", json=STORES)


def link(hass, entry, customer=CUSTOMER):
    hass.config_entries.async_update_entry(
        entry,
        options={**entry.options, "carwash_email": BG_EMAIL, "carwash_password": BG_PASSWORD,
                 "carwash_customer": customer},
    )


def bg_calls(mock):
    return [c for c in mock.mock_calls if str(c[1]).startswith(API_URL)]


async def test_nothing_is_added_or_asked_without_an_account(hass, entry, cloud):
    await setup(hass, entry)
    assert hass.states.get(PLAN) is None and hass.states.get(SELECT) is None
    assert bg_calls(cloud) == []


async def test_linked_account_shows_plan_last_wash_and_car_wash(hass, entry, cloud):
    boss_gloss(cloud)
    link(hass, entry)
    await setup(hass, entry)

    plan = hass.states.get(PLAN)
    assert plan.state == "The Wash"  # the active one, not the expired one
    assert plan.attributes["price"] == 39.9
    assert plan.attributes["vehicle"] == "Opel Astra"
    assert plan.attributes["portal_url"] == f"https://oma.bossgloss.fi/{CUSTOMER}"

    last = hass.states.get(LAST)
    assert last.state == "2026-12-04T15:30:00+00:00"  # the newest wash
    assert last.attributes["car_wash"] == "Tampere Lielahti"
    assert last.attributes["lane"] == 2

    select = hass.states.get(SELECT)
    assert select.attributes["options"] == ["Espoo Iso Omena", "Tampere Lielahti", "Vantaa"]
    assert select.state == "Tampere Lielahti"  # the car wash on the plan
    opened = hass.states.get(OPEN)
    assert opened.state == "open"
    assert opened.attributes["opening_time"] == "06:00:00"


async def test_only_reads_and_sends_the_token(hass, entry, cloud):
    boss_gloss(cloud)
    link(hass, entry)
    await setup(hass, entry)
    calls = bg_calls(cloud)
    assert {c[0].lower() for c in calls} == {"post", "get"}
    assert [str(c[1]) for c in calls if c[0].lower() == "post"] == [f"{API_URL}/auth/sign-in/email"]
    for method, url, data, headers in calls:
        if method.lower() == "get":
            assert headers["Authorization"] == f"Bearer {TOKEN}"
            assert BG_PASSWORD not in str(headers)


async def test_choosing_a_car_wash_is_kept_and_changes_nothing_remote(hass, entry, cloud, hass_storage):
    boss_gloss(cloud)
    link(hass, entry)
    await setup(hass, entry)
    before = len(bg_calls(cloud))
    await hass.services.async_call(
        "select", "select_option", {"entity_id": SELECT, "option": "Espoo Iso Omena"}, blocking=True
    )
    await hass.async_block_till_done()
    assert hass.states.get(SELECT).state == "Espoo Iso Omena"
    assert hass.states.get(OPEN).state == "closed"
    assert len(bg_calls(cloud)) == before
    assert hass_storage[f"{DOMAIN}.{entry.entry_id}.carwash"]["data"] == {"store": "7"}

    await hass.services.async_call(
        "select", "select_option", {"entity_id": SELECT, "option": "Vantaa"}, blocking=True
    )
    assert hass.states.get(OPEN).state == "temporarily_closed"


async def test_boss_gloss_down_does_not_stop_the_heater(hass, entry, cloud):
    boss_gloss(cloud, sign_in_status=503)
    link(hass, entry)
    await setup(hass, entry)
    assert entry.state is ConfigEntryState.LOADED
    assert hass.states.get("switch.van_heating").state == "off"
    assert hass.states.get(PLAN).state == "unavailable"
    assert hass.states.get(SELECT).state == "unavailable"


async def test_options_link_checks_the_sign_in(hass, entry, cloud):
    await setup(hass, entry)
    boss_gloss(cloud, sign_in_status=401)
    r = await open_options(hass, entry, "carwash")
    assert r["step_id"] == "carwash"
    r = await hass.config_entries.options.async_configure(
        r["flow_id"], {"carwash_email": BG_EMAIL, "carwash_password": "wrong"}
    )
    assert r["errors"] == {"base": "carwash_auth"}


async def test_options_link_finds_the_customer_number(hass, entry, cloud):
    await setup(hass, entry)
    boss_gloss(cloud)
    r = await open_options(hass, entry, "carwash")
    r = await hass.config_entries.options.async_configure(
        r["flow_id"], {"carwash_email": " Wash@Example.com ", "carwash_password": BG_PASSWORD}
    )
    assert r["type"] == "create_entry"
    await hass.async_block_till_done()
    assert entry.options["carwash_customer"] == CUSTOMER
    assert entry.state is ConfigEntryState.LOADED
    assert hass.states.get(PLAN).state == "The Wash"  # reloaded with the new entities


async def test_options_refuse_a_customer_number_from_another_account(hass, entry, cloud):
    await setup(hass, entry)
    boss_gloss(cloud)
    r = await open_options(hass, entry, "carwash")
    r = await hass.config_entries.options.async_configure(
        r["flow_id"], {"carwash_email": BG_EMAIL, "carwash_password": BG_PASSWORD, "carwash_customer": "99999"}
    )
    assert r["errors"] == {"carwash_customer": "carwash_customer"}
    r = await hass.config_entries.options.async_configure(
        r["flow_id"], {"carwash_email": BG_EMAIL, "carwash_password": BG_PASSWORD, "carwash_customer": "../x"}
    )
    assert r["errors"] == {"carwash_customer": "carwash_customer"}


async def test_options_keep_the_password_and_unlink(hass, entry, cloud):
    boss_gloss(cloud)
    link(hass, entry)
    await setup(hass, entry)
    r = await open_options(hass, entry, "carwash")
    r = await hass.config_entries.options.async_configure(r["flow_id"], {"carwash_email": BG_EMAIL})
    assert r["type"] == "create_entry"
    assert entry.options["carwash_password"] == BG_PASSWORD

    r = await open_options(hass, entry, "carwash")
    r = await hass.config_entries.options.async_configure(r["flow_id"], {})
    await hass.async_block_till_done()
    assert entry.options["carwash_email"] is None and entry.options["carwash_password"] is None
    assert entry.state is ConfigEntryState.LOADED
    assert hass.states.get(PLAN) is None or hass.states.get(PLAN).state == "unavailable"


async def test_diagnostics_leave_out_the_account(hass, entry, cloud):
    boss_gloss(cloud)
    link(hass, entry)
    await setup(hass, entry)
    diag = await async_get_config_entry_diagnostics(hass, entry)
    text = str(diag)
    for secret in (BG_EMAIL, BG_PASSWORD, CUSTOMER, TOKEN, "Opel"):
        assert secret not in text
    assert diag["carwash"]["subscriptions"] == 2


async def test_panel_gets_the_car_wash_entities(hass, entry, cloud):
    from custom_components.eberspaecher.panel import panel_config

    boss_gloss(cloud)
    link(hass, entry)
    await setup(hass, entry)
    config = panel_config(hass, entry.runtime_data)
    registry = er.async_get(hass)
    assert config["entities"]["carwash"] == registry.async_get_entity_id("select", DOMAIN, f"{IMEI}_carwash")
    assert config["entities"]["carwash_open"] == OPEN
    assert config["carwash_url"] == f"https://oma.bossgloss.fi/{CUSTOMER}"

