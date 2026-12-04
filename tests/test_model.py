import importlib.util
from datetime import date,timedelta
from pathlib import Path
import unittest
path=Path(__file__).parents[1]/"custom_components/akureyri_sorphirda/model.py"
spec=importlib.util.spec_from_file_location("waste_model",path)
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
d=m.load_data()
class ModelTests(unittest.TestCase):
    def test_all_routes(self):
        self.assertEqual(len(d['schedule']['sorp']),6)
        self.assertEqual(len(d['schedule']['endurvinnsla']),8)
        for g,zones in d['schedule'].items():
            for z in zones:
                dates=m.windows(d,g,z)
                self.assertTrue(all(a<=b and a.year==2026 and b.year==2026 for a,b in dates))
                self.assertTrue(all(x[1]<y[0] for x,y in zip(dates,dates[1:])))
                for i in range(365):
                    day=date(2026,1,1)+timedelta(days=i)
                    self.assertEqual(m.next_window(d,g,z,day),next((p for p in dates if p[1]>=day),None))
    def test_weekend(self):
        a,b=date(2026,12,17),date(2026,12,21)
        self.assertEqual(list(m.calendar_segments(a,b)),[(a,date(2026,12,19)),(b,date(2026,12,22))])
        self.assertFalse(m.active(d,'endurvinnsla','gult',date(2026,12,19)))
        self.assertTrue(m.active(d,'endurvinnsla','gult',b))
    def test_reminders_all_combinations(self):
        for a in d['schedule']['sorp']:
            for b in d['schedule']['endurvinnsla']:
                s={'sorp':a,'endurvinnsla':b}
                for i in range(365):
                    day=date(2026,1,1)+timedelta(days=i)
                    self.assertEqual(m.due(d,s,day,1),m.due(d,s,day+timedelta(days=1),0))
                    for _,start,end in m.due(d,s,day,0): self.assertEqual(start,day)
    def test_expired(self):
        day=date(2027,1,1)
        self.assertIsNone(m.active(d,'sorp','gult',day))
        self.assertIsNone(m.next_window(d,'sorp','gult',day))
        self.assertEqual(m.due(d,{'sorp':'gult','endurvinnsla':'gult'},day,0),[])
    def test_december(self):
        s={'sorp':'gult','endurvinnsla':'gult'}
        self.assertEqual(m.due(d,s,date(2026,12,13),1)[0][0],'sorp')
        self.assertEqual(m.due(d,s,date(2026,12,17),0)[0][0],'endurvinnsla')
        self.assertEqual(m.due(d,s,date(2026,12,21),0),[])

    def test_municipality_selection_does_not_infer_a_route(self):
        data = m.load_data()
        settings = {"sorp": "gult", "endurvinnsla": "gult"}
        self.assertEqual(m.municipality_data(data, settings), (data, settings))
        for municipality, neighborhood in (
            ("horgarsveit", "lonsbakki"),
            ("horgarsveit", "hjalteyri"),
            ("eyjafjardarsveit", "olduhverfi"),
        ):
            regional, selected = m.municipality_data(
                data, {**settings, "municipality": municipality, "neighborhood": neighborhood}
            )
            self.assertEqual(selected["neighborhood"], neighborhood)
            self.assertEqual(selected["sorp"], "sameiginlegt")
            self.assertFalse(m.due(regional, selected, date(2027, 1, 4), 0))
            self.assertIsNone(m.next_window(regional, "sorp", selected["sorp"], date(2027, 1, 4)))

if __name__=='__main__':unittest.main()
