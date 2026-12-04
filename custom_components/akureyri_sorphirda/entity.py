from homeassistant.helpers.entity import Entity, DeviceInfo
from homeassistant.helpers.dispatcher import async_dispatcher_connect
from homeassistant.util import dt as dt_util
from .const import DOMAIN

class WasteEntity(Entity):
    _attr_should_poll = False
    _attr_has_entity_name = True

    def __init__(self, entry, runtime, key, name, icon=None):
        self.runtime = runtime
        self.data = runtime["data"]
        self.settings = runtime["settings"]
        self._attr_unique_id = f"{entry.entry_id}_{key}"
        self._attr_name = name
        if icon:
            self._attr_icon = icon
        self._attr_device_info = DeviceInfo(identifiers={(DOMAIN, entry.entry_id)}, name="Akureyri Sorphirða", model="Sorphirðudagatal")

    @property
    def today(self):
        return dt_util.now().date()

    async def async_added_to_hass(self):
        await super().async_added_to_hass()
        self.async_on_remove(async_dispatcher_connect(self.hass, self.runtime["signal"], self.async_write_ha_state))
