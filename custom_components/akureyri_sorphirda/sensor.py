from homeassistant.components.sensor import SensorEntity, SensorDeviceClass
from .const import DOMAIN, GROUPS, GROUP_NAMES, ZONES
from .entity import WasteEntity
from .model import next_window, covered

async def async_setup_entry(hass, entry, async_add_entities):
    runtime = hass.data[DOMAIN][entry.entry_id]
    entities = [ScheduleSensor(entry, runtime)]
    for group in GROUPS:
        entities += [NextSensor(entry, runtime, group, kind) for kind in ("date", "days")]
    async_add_entities(entities)

class ScheduleSensor(WasteEntity, SensorEntity):
    _unrecorded_attributes = frozenset({"schedule", "areas", "zones"})
    def __init__(self, entry, runtime):
        super().__init__(entry,runtime,"calendar_data","Dagatalsgögn","mdi:calendar-month")

    @property
    def native_value(self):
        return str(self.data["year"]) if covered(self.data,self.today) else "expired" if self.today.isoformat() > self.data["valid_until"] else "not_started"

    @property
    def extra_state_attributes(self):
        return {"akureyri_sorphirda_data": True, "municipality": self.settings.get("municipality", "akureyri"), "neighborhood": self.settings.get("neighborhood"), "year": self.data["year"], "valid_from":self.data["valid_from"], "valid_until":self.data["valid_until"], "selected": {g:self.settings[g] for g in GROUPS}, "schedule":self.data["schedule"], "areas":self.data["areas"], "zones":ZONES}

class NextSensor(WasteEntity, SensorEntity):
    def __init__(self, entry, runtime, group, kind):
        super().__init__(entry,runtime,f"{group}_{kind}",f"{GROUP_NAMES[group]} – {'næsta tæming' if kind == 'date' else 'dagar í tæmingu'}","mdi:trash-can-outline")
        self.group, self.kind = group, kind
        if kind == "date":
            self._attr_device_class = SensorDeviceClass.DATE
        else:
            self._attr_native_unit_of_measurement = "d"

    @property
    def native_value(self):
        event = next_window(self.data,self.group,self.settings[self.group],self.today)
        if event is None:
            return None
        return event[0] if self.kind == "date" else max(0,(event[0]-self.today).days)

    @property
    def extra_state_attributes(self):
        zone=self.settings[self.group]
        event=next_window(self.data,self.group,zone,self.today)
        return {"group":self.group,"zone":zone,"area":self.data["areas"][self.group][zone],"start":event[0].isoformat() if event else None,"end":event[1].isoformat() if event else None,"is_window":bool(event and event[0]!=event[1])}
