"""Local, read-only waste collection integration."""
from datetime import time
import logging
from homeassistant.const import Platform
from homeassistant.helpers.dispatcher import async_dispatcher_send
from homeassistant.helpers.event import async_track_time_change
from homeassistant.util import dt as dt_util
from .const import DOMAIN, DEFAULTS, GROUP_NAMES
from .model import load_data, due, municipality_data

_LOGGER = logging.getLogger(__name__)
PLATFORMS = [Platform.SENSOR, Platform.BINARY_SENSOR, Platform.CALENDAR]

async def async_setup_entry(hass, entry):
    data = await hass.async_add_executor_job(load_data)
    settings = {**DEFAULTS, **entry.data, **entry.options}
    data, settings = municipality_data(data, settings)
    runtime = {"data": data, "settings": settings, "signal": f"{DOMAIN}_{entry.entry_id}"}
    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = runtime

    async def refresh(_now):
        async_dispatcher_send(hass, runtime["signal"])

    entry.async_on_unload(async_track_time_change(hass, refresh, hour=0, minute=0, second=0))

    async def remind(offset):
        items = due(data, settings, dt_util.now().date(), offset)
        if not items:
            return
        lines = []
        for group, a, b in items:
            period = f"{a:%d.%m.%Y}" if a == b else f"{a:%d.%m.}–{b:%d.%m.%Y} (tæmingartímabil)"
            lines.append(f"{GROUP_NAMES[group]}: {period}")
        message = "\n".join(lines)
        title = "Sorphirða á morgun" if offset else "Sorphirða í dag / tímabil hefst"
        target = settings["notify_service"]
        if target == "persistent_notification.create":
            domain, service = "persistent_notification", "create"
        elif target.startswith("notify.") and target != "notify.send_message":
            domain, service = target.split(".", 1)
        else:
            return
        if not hass.services.has_service(domain, service):
            _LOGGER.warning("Notification action %s is not available", target)
            return
        try:
            await hass.services.async_call(domain, service, {"title": title, "message": message}, blocking=True)
        except Exception:
            _LOGGER.exception("Unable to send waste collection notification")

    async def today_reminder(_now):
        await remind(0)

    async def tomorrow_reminder(_now):
        await remind(1)

    if settings["notify_service"] != "none":
        for enabled, key, callback in (("notify_today","today_time",today_reminder),("notify_tomorrow","tomorrow_time",tomorrow_reminder)):
            if settings[enabled]:
                at = time.fromisoformat(settings[key])
                entry.async_on_unload(async_track_time_change(hass, callback, hour=at.hour, minute=at.minute, second=at.second))
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    entry.async_on_unload(entry.add_update_listener(_reload))
    return True

async def _reload(hass, entry):
    await hass.config_entries.async_reload(entry.entry_id)

async def async_unload_entry(hass, entry):
    if not await hass.config_entries.async_unload_platforms(entry, PLATFORMS):
        return False
    hass.data[DOMAIN].pop(entry.entry_id, None)
    return True
