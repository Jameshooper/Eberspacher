"""A cloud that keeps saying "on" long after the heater can still be running."""
from __future__ import annotations

from datetime import time, timedelta

from custom_components.eberspaecher import schedule as schedule_module

from .conftest import calls_to, heater
from .test_schedule import (  # noqa: F401 (scheduled is a fixture)
    SENSOR,
    at,
    scheduled,
    set_heater_reply,
)

SWITCH = "switch.van_heating"
LAST_HEATED = "sensor.van_last_heated"
RUNNING = {"state": "ON", "heaterState": "ON", "currentOperation": {"remainingRuntime": 37}}


async def report(entry, cloud, hass, **state):
    set_heater_reply(cloud, heater(**state))
    await entry.runtime_data.async_refresh()
    await hass.async_block_till_done()


def stuck_notes(notes):
    return [n for n in notes if "2 hours" in n.data["title"]]


async def test_on_for_two_hours_is_still_on(hass, scheduled, cloud, freezer):
    entry, notes = scheduled
    await report(entry, cloud, hass, **RUNNING)
    freezer.tick(timedelta(minutes=120))
    await report(entry, cloud, hass, **RUNNING)
    assert hass.states.get(SWITCH).state == "on"
    assert stuck_notes(notes) == []


async def test_on_too_long_notifies_once_and_shows_off(hass, scheduled, cloud, freezer):
    entry, notes = scheduled
    await report(entry, cloud, hass, **RUNNING)
    freezer.tick(timedelta(minutes=126))
    await report(entry, cloud, hass, **RUNNING)
    freezer.tick(timedelta(minutes=10))
    await report(entry, cloud, hass, **RUNNING)
    assert len(stuck_notes(notes)) == 1
    assert hass.states.get(SWITCH).state == "off"
    assert hass.states.get(SWITCH).attributes["stuck_on"] is True


async def test_stuck_on_does_not_count_as_heating(hass, scheduled, cloud, freezer):
    entry, _ = scheduled
    await report(entry, cloud, hass, **RUNNING)
    freezer.tick(timedelta(minutes=126))
    await report(entry, cloud, hass, **RUNNING)
    before = hass.states.get(LAST_HEATED).state
    freezer.tick(timedelta(minutes=10))
    await report(entry, cloud, hass, **RUNNING)
    assert hass.states.get(LAST_HEATED).state == before


async def test_schedule_starts_despite_stuck_on(hass, scheduled, cloud, freezer):
    entry, _ = scheduled
    await report(entry, cloud, hass, **RUNNING)
    freezer.tick(timedelta(hours=14))
    await report(entry, cloud, hass, **RUNNING)
    await entry.runtime_data.scheduler.async_run(time(6, 30), at(6, 30))
    assert calls_to(cloud, "PUT", "/heaters/1")[-1][2]["operationMode"] == "HEATING"


async def test_a_new_start_restarts_the_clock(hass, scheduled, cloud, freezer):
    entry, _ = scheduled
    await report(entry, cloud, hass, **RUNNING)
    freezer.tick(timedelta(hours=14))
    await report(entry, cloud, hass, **RUNNING)
    await hass.services.async_call("switch", "turn_on", {"entity_id": SWITCH}, blocking=True)
    await report(entry, cloud, hass, **RUNNING)
    assert hass.states.get(SWITCH).state == "on"
    assert hass.states.get(SWITCH).attributes["stuck_on"] is False


async def test_off_resets_the_clock(hass, scheduled, cloud, freezer):
    entry, notes = scheduled
    await report(entry, cloud, hass, **RUNNING)
    freezer.tick(timedelta(minutes=100))
    await report(entry, cloud, hass)
    await report(entry, cloud, hass, **RUNNING)
    freezer.tick(timedelta(minutes=100))
    await report(entry, cloud, hass, **RUNNING)
    assert stuck_notes(notes) == []


async def test_skip_because_already_running_says_so(hass, scheduled, cloud):
    entry, notes = scheduled
    await report(entry, cloud, hass, **RUNNING)
    sched = entry.runtime_data.scheduler
    await sched.async_run(time(6, 30), at(6, 30))
    assert calls_to(cloud, "PUT", "/heaters/1") == []
    assert "not started" in notes[-1].data["title"]
    assert "already" in sched.last_result


# --- home, with the outdoor sensor unavailable --------------------------------

async def test_missing_sensor_asks_the_car_for_a_fresh_reading(
    hass, scheduled, cloud, monkeypatch
):
    monkeypatch.setattr(schedule_module, "CAR_READING_WAIT", 0)
    entry, _ = scheduled
    hass.states.async_set(SENSOR, "unavailable")
    set_heater_reply(cloud, heater(lastMeasuredTemperature={"temperature": -12}))
    await entry.runtime_data.scheduler.async_run(time(6, 30), at(6, 30))
    assert len(calls_to(cloud, "POST", "/temperature")) == 1
    assert calls_to(cloud, "PUT", "/heaters/1")[-1][2]["runtime"] == 100


async def test_working_sensor_does_not_wake_the_car(hass, scheduled, cloud):
    entry, _ = scheduled
    await entry.runtime_data.scheduler.async_run(time(6, 30), at(6, 30))
    assert calls_to(cloud, "POST", "/temperature") == []
