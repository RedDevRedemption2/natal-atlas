import sys, unittest, datetime as dt
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from calculate import calculate, validate, angular, position, jd, chart

# Synthetic fixture, not a real user's birth record.
FIXTURE={'birth_date':'2000-01-01','birth_time':'12:00','birthplace':'Synthetic equator reference, Greenwich meridian','latitude':0.0,'longitude':0.0,'timezone':'Etc/UTC','utc_offset':'+00:00','uncertainty_minutes':2,'transit_start':'2028-01-01','transit_end':'2031-01-01','output_language':'English'}
class EngineTests(unittest.TestCase):
    def test_j2000(self): self.assertAlmostEqual(jd(dt.datetime(2000,1,1,12,tzinfo=dt.timezone.utc)),2451545.0)
    def test_every_field_required(self):
        for k in FIXTURE:
            x=FIXTURE.copy();del x[k]
            with self.subTest(k=k), self.assertRaises(ValueError):validate(x)
    def test_unknown_field(self):
        with self.assertRaises(ValueError):validate({**FIXTURE,'extra':True})
    def test_offset_mismatch(self):
        with self.assertRaises(ValueError):validate({**FIXTURE,'utc_offset':'+01:00'})
    def test_polar_reject(self):
        with self.assertRaises(ValueError):validate({**FIXTURE,'latitude':75})
    def test_dst_fold(self):
        x={**FIXTURE,'birth_date':'2020-11-01','birth_time':'01:30','timezone':'America/New_York'}
        a=validate({**x,'utc_offset':'-04:00'})[0];b=validate({**x,'utc_offset':'-05:00'})[0]
        self.assertAlmostEqual((jd(b)-jd(a))*24,1,places=6)
    def test_dst_gap(self):
        with self.assertRaises(ValueError):validate({**FIXTURE,'birth_date':'2020-03-08','birth_time':'02:30','timezone':'America/New_York','utc_offset':'-05:00'})
    def test_wrap(self):
        self.assertEqual(angular(359,1),2); self.assertEqual(position(359.99999)['sign'],'Aries')
    def test_pipeline(self):
        r=calculate(FIXTURE);b=r['base'];self.assertEqual(len(b['planets']),11);self.assertEqual(len(b['cusps']),12);self.assertEqual(len(r['samples']),5);self.assertEqual(r['samples'][2]['ascendant'],b['ascendant']);self.assertTrue(all(1<=p['house']<=12 for p in b['planets']));self.assertTrue(all(a['orb']<=a['orb_limit'] for a in b['aspects']));self.assertTrue(r['transits']);self.assertTrue(all(t['residual_deg']<1e-5 for t in r['transits']))
if __name__=='__main__':unittest.main()
