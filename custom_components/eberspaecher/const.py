"""Constants for the Eberspächer EasyStart Web integration."""

from __future__ import annotations

from datetime import timedelta

DOMAIN = "eberspaecher"

# The cloud is polled gently: slowly when idle, a bit faster while a run is active.
UPDATE_INTERVAL_IDLE = timedelta(minutes=10)

# Options: how often to check the status while nothing is running. 0 = off (no
# background polling while idle; commands, running heaters and restarts still refresh).
CONF_IDLE_INTERVAL = "idle_interval"
DEFAULT_IDLE_INTERVAL = 10
IDLE_INTERVAL_CHOICES = [0, 5, 10, 15, 30, 60]
UPDATE_INTERVAL_ACTIVE = timedelta(minutes=5)

# How long the list of registered devices is cached between full lookups.
CALLS_CACHE_SECONDS = 6 * 60 * 60

# Delay before re-reading the state after a command, so the cloud can catch up.
REFRESH_DELAY_COMMAND = 15
REFRESH_DELAY_TEMPERATURE = 30

# While the cloud reports a transitional state (e.g. ACTIVATION_REQUESTED), re-read
# every SETTLE_DELAY seconds, at most SETTLE_MAX_READS times in a row, so the
# status catches up without waiting for the next regular poll.
SETTLE_DELAY = 45
SETTLE_MAX_READS = 6
TRANSITIONAL_SUFFIX = "_REQUESTED"

MODE_HEATING = "HEATING"
MODE_VENTILATION = "VENTILATION"
MODE_OFF = "OFF"

STATE_ON = "ON"
# The longest run is 2 hours, and the cloud is read every 5 minutes while on. A heater
# still reported on after this is a state the cloud never updated.
STALE_AFTER = timedelta(minutes=125)

DEFAULT_RUNTIME = 30
DEFAULT_MIN_RUNTIME = 10
DEFAULT_MAX_RUNTIME = 120

# Failed updates in a row before a "cloud unreachable" repair issue is raised.
FAILURES_BEFORE_ISSUE = 6

# Schedule options (stored in the config entry options).
CONF_SCHEDULE_ENABLED = "schedule_enabled"
CONF_READY_BY = "ready_by"
CONF_WEEKDAYS = "weekdays"
# A second group of days with its own ready-by time (for example the weekend).
CONF_ALT_READY_BY = "alt_ready_by"
CONF_ALT_WEEKDAYS = "alt_weekdays"
CONF_ALT_LEARNED_ONLY = "alt_learned_only"  # second days run only where a time was learned
CONF_LEARN_ALTERNATE = "learn_alternate"  # odd and even weeks are learned apart
CONF_ALT_ENABLED = "alt_enabled"  # off keeps the time but skips those days
CONF_TEMPERATURE_ENTITY = "temperature_entity"
CONF_NOTIFY_SERVICE = "notify_service"
CONF_NO_HEAT_ABOVE = "no_heat_above"
CONF_MILD_RUNTIME = "mild_runtime"
CONF_COLD_BELOW = "cold_below"
CONF_COLD_RUNTIME = "cold_runtime"
CONF_VERY_COLD_BELOW = "very_cold_below"
CONF_VERY_COLD_RUNTIME = "very_cold_runtime"
CONF_VENT_ENABLED = "vent_enabled"
CONF_VENT_ABOVE = "vent_above"
CONF_VENT_RUNTIME = "vent_runtime"

# Reminder to run the heater now and then (stored in the config entry options).
CONF_REMINDER_ENABLED = "reminder_enabled"
CONF_REMINDER_DAYS = "reminder_days"
DEFAULT_REMINDER_DAYS = 30
# Weekly check that the unit in the car still answers (stored in the config entry options).
CONF_CAR_CHECK_ENABLED = "car_check_enabled"

# Learning when you leave (stored in the config entry options).
CONF_LEARN_ENABLED = "learn_enabled"
CONF_LEARN_ENTITY = "learn_entity"
CONF_LEARN_STATE = "learn_state"
CONF_LEARN_TRACKER = "learn_tracker"
CONF_LEARN_MARGIN = "learn_margin"
DEFAULT_LEARN_STATE = "CarPlay"
DEFAULT_LEARN_MARGIN = 5

# The second schedule: warm the car before leaving work.
CONF_WORK_ENABLED = "work_enabled"
CONF_WORK_READY_BY = "work_ready_by"
CONF_WORK_WEEKDAYS = "work_weekdays"
CONF_WORK_TEMPERATURE_ENTITY = "work_temperature_entity"
DEFAULT_WORK_READY_BY = "16:30:00"

LEG_HOME = "home"
LEG_WORK = "work"
# The day a one-off ready-by time ran, kept with the schedules' start days. The morning
# schedule skips that day.
LEG_ONCE = "once"

WEEKDAYS = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]
# The device the schedule controls, chosen once and kept (config entry data).
CONF_SCHEDULE_DEVICE = "schedule_device"

# The control panel in the sidebar (see panel.py). The car sensors are optional.
CONF_HUD_ENABLED = "hud_enabled"
CONF_HUD_EV = "hud_ev"
CONF_HUD_FUEL = "hud_fuel"
CONF_HUD_EV_RANGE = "hud_ev_range"
CONF_HUD_FUEL_RANGE = "hud_fuel_range"
CONF_HUD_ODOMETER = "hud_odometer"
CONF_HUD_BATTERY_12V = "hud_battery_12v"
