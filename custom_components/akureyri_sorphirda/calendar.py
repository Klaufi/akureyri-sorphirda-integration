from datetime import datetime, time, timedelta
from homeassistant.components.calendar import CalendarEntity, CalendarEvent
from homeassistant.util import dt as dt_util
from .const import DOMAIN, BINS, ZONES
from .entity import WasteEntity
from .model import windows, calendar_segments

async def async_setup_entry(hass, entry, async_add_entities):
    runtime=hass.data[DOMAIN][entry.entry_id]
    async_add_entities([WasteCalendar(entry,runtime,b) for b in BINS])

class WasteCalendar(WasteEntity, CalendarEntity):
    def __init__(self,entry,runtime,bin_info):
        key,name,self.group,color=bin_info
        super().__init__(entry,runtime,f"calendar_{key}",name,"mdi:trash-can-outline")
        self._attr_initial_color=color
        zone=self.settings[self.group]
        area=self.data["areas"][self.group][zone]
        self.events=[CalendarEvent(start=start,end=end,summary=name + (" (tæmingartímabil)" if a!=b else ""),description=f"{ZONES[zone][0]}: {area}. {f'Tímabil {a:%d.%m.}–{b:%d.%m.%Y}. Nákvæmur tæmingardagur innan tímabils er óþekktur.' if a!=b else 'Áætluð tæming samkvæmt Terra.'}",uid=f"{key}-{zone}-{start.isoformat()}") for a,b in windows(self.data,self.group,zone) for start,end in calendar_segments(a,b)]

    @property
    def event(self):
        return next((e for e in self.events if e.end>self.today),None)

    async def async_get_events(self,hass,start_date,end_date):
        start_date=dt_util.as_local(start_date)
        end_date=dt_util.as_local(end_date)
        def midnight(day):
            return datetime.combine(day,time.min,tzinfo=start_date.tzinfo)
        return [e for e in self.events if midnight(e.end)>start_date and midnight(e.start)<end_date]
