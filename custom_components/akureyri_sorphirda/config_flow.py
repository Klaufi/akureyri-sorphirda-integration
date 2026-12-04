"""UI-only configuration and notification options."""
from datetime import time
import voluptuous as vol
from homeassistant import config_entries
from homeassistant.helpers import selector
from .const import DOMAIN, DEFAULTS, ZONES
from .model import load_data


def schema(hass, data, current):
    fields = {}
    for group, zones in data["areas"].items():
        choices = [selector.SelectOptionDict(value=z, label=f"{ZONES[z][0]}: {area}") for z, area in zones.items()]
        fields[vol.Required(group, default=current[group])] = selector.SelectSelector(selector.SelectSelectorConfig(options=choices, mode=selector.SelectSelectorMode.DROPDOWN))
    choices = {"none": "Engar tilkynningar", "persistent_notification.create": "Tilkynning í Home Assistant"}
    choices.update({f"notify.{name}": f"notify.{name}" for name in hass.services.async_services().get("notify", {}) if name.startswith("mobile_app_")})
    if current["notify_service"] not in choices:
        choices[current["notify_service"]] = current["notify_service"] + " (ekki fundin)"
    fields[vol.Required("notify_service", default=current["notify_service"])] = selector.SelectSelector(selector.SelectSelectorConfig(options=[selector.SelectOptionDict(value=k,label=v) for k,v in choices.items()], mode=selector.SelectSelectorMode.DROPDOWN))
    for key in ("notify_today", "notify_tomorrow"):
        fields[vol.Required(key, default=current[key])] = selector.BooleanSelector()
    for key in ("today_time", "tomorrow_time"):
        fields[vol.Required(key, default=current[key])] = selector.TimeSelector()
    return vol.Schema(fields)


def validate(user_input, data):
    errors = {}
    for group in ("sorp", "endurvinnsla"):
        if user_input[group] not in data["areas"][group]:
            errors[group] = "invalid_zone"
    for key in ("today_time", "tomorrow_time"):
        try:
            value = time.fromisoformat(user_input[key])
            if value.tzinfo is not None:
                raise ValueError
        except (ValueError, TypeError):
            errors[key] = "invalid_time"
    return errors


class ConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        if self._async_current_entries():
            return self.async_abort(reason="already_configured")
        data = await self.hass.async_add_executor_job(load_data)
        errors = validate(user_input, data) if user_input else {}
        if user_input is not None and not errors:
            await self.async_set_unique_id(DOMAIN)
            self._abort_if_unique_id_configured()
            return self.async_create_entry(title="Akureyri Sorphirða", data=user_input)
        return self.async_show_form(step_id="user", data_schema=schema(self.hass, data, {**DEFAULTS, **(user_input or {})}), errors=errors)

    @staticmethod
    def async_get_options_flow(config_entry):
        return OptionsFlow()


class OptionsFlow(config_entries.OptionsFlow):
    async def async_step_init(self, user_input=None):
        data = await self.hass.async_add_executor_job(load_data)
        errors = validate(user_input, data) if user_input else {}
        if user_input is not None and not errors:
            return self.async_create_entry(title="", data=user_input)
        current = {**DEFAULTS, **self.config_entry.data, **self.config_entry.options, **(user_input or {})}
        return self.async_show_form(step_id="init", data_schema=schema(self.hass,data,current), errors=errors)
