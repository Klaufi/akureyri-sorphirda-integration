from datetime import timedelta
from homeassistant.components.binary_sensor import BinarySensorEntity
from .const import DOMAIN, GROUPS, GROUP_NAMES
from .entity import WasteEntity
from .model import active, starts, covered

async def async_setup_entry(hass, entry, async_add_entities):
    runtime=hass.data[DOMAIN][entry.entry_id]
    async_add_entities([CollectionSensor(entry,runtime,g,k) for g in GROUPS for k in ("today","tomorrow","starts_today")])

class CollectionSensor(WasteEntity, BinarySensorEntity):
    def __init__(self,entry,runtime,group,kind):
        label={"today":"tæmingartímabil í dag","tomorrow":"tæming hefst á morgun","starts_today":"tæming hefst í dag"}[kind]
        super().__init__(entry,runtime,f"{group}_{kind}",f"{GROUP_NAMES[group]} – {label}","mdi:calendar-check")
        self.group,self.kind=group,kind

    @property
    def is_on(self):
        zone=self.settings[self.group]
        day=self.today + timedelta(days=self.kind=="tomorrow")
        if not covered(self.data,day):
            return None
        if self.kind=="today":
            return active(self.data,self.group,zone,day)
        return bool(starts(self.data,self.group,zone,day))

    @property
    def extra_state_attributes(self):
        return {"group":self.group,"zone":self.settings[self.group],"kind":self.kind}
