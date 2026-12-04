"""UI-only configuration and notification options."""
from datetime import time
import voluptuous as vol
from homeassistant import config_entries
from homeassistant.helpers import selector
from .const import DOMAIN, DEFAULTS, ZONES, MUNICIPALITIES
from .model import load_data


def select_field(choices):
    return selector.SelectSelector(selector.SelectSelectorConfig(
        options=[selector.SelectOptionDict(value=value, label=label)
                 for value, label in choices.items()],
        mode=selector.SelectSelectorMode.DROPDOWN,
    ))


def municipality_schema(current):
    return vol.Schema({
        vol.Required("municipality", default=current.get("municipality", "akureyri")):
            select_field({key: name for key, (name, _) in MUNICIPALITIES.items()})
    })


def schema(hass, data, current, municipality):
    fields = {}
    if municipality == "akureyri":
        for group, zones in data["areas"].items():
            choices = {zone: f"{ZONES[zone][0]}: {area}" for zone, area in zones.items()}
            fields[vol.Required(group, default=current[group])] = select_field(choices)
    else:
        neighborhoods = MUNICIPALITIES[municipality][1]
        neighborhood = current.get("neighborhood")
        default = neighborhood if neighborhood in neighborhoods else "dreifbyli"
        fields[vol.Required("neighborhood", default=default)] = select_field(neighborhoods)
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


def validate(user_input, data, municipality):
    errors = {}
    if municipality == "akureyri":
        for group in ("sorp", "endurvinnsla"):
            if user_input.get(group) not in data["areas"][group]:
                errors[group] = "invalid_zone"
    elif user_input.get("neighborhood") not in MUNICIPALITIES[municipality][1]:
        errors["neighborhood"] = "invalid_zone"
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
        if user_input is not None:
            self._municipality = user_input["municipality"]
            return await self.async_step_settings()
        return self.async_show_form(step_id="user", data_schema=municipality_schema({}))

    async def async_step_settings(self, user_input=None):
        data = await self.hass.async_add_executor_job(load_data)
        errors = validate(user_input, data, self._municipality) if user_input else {}
        if user_input is not None and not errors:
            await self.async_set_unique_id(DOMAIN)
            self._abort_if_unique_id_configured()
            return self.async_create_entry(
                title="Akureyri Sorphirða",
                data={**user_input, "municipality": self._municipality},
            )
        return self.async_show_form(
            step_id="settings",
            data_schema=schema(self.hass, data, {**DEFAULTS, **(user_input or {})}, self._municipality),
            errors=errors,
        )

    @staticmethod
    def async_get_options_flow(config_entry):
        return OptionsFlow()


class OptionsFlow(config_entries.OptionsFlow):
    @property
    def current(self):
        return {**DEFAULTS, **self.config_entry.data, **self.config_entry.options}

    async def async_step_init(self, user_input=None):
        if user_input is not None:
            self._municipality = user_input["municipality"]
            return await self.async_step_settings()
        return self.async_show_form(step_id="init", data_schema=municipality_schema(self.current))

    async def async_step_settings(self, user_input=None):
        data = await self.hass.async_add_executor_job(load_data)
        current = self.current
        errors = validate(user_input, data, self._municipality) if user_input else {}
        if user_input is not None and not errors:
            return self.async_create_entry(
                title="",
                data={**current, **user_input, "municipality": self._municipality},
            )
        return self.async_show_form(
            step_id="settings",
            data_schema=schema(self.hass, data, {**current, **(user_input or {})}, self._municipality),
            errors=errors,
        )
