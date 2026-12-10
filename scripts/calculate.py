#!/usr/bin/env python3
"""Deterministic natal chart engine. No network, no input defaults."""
import argparse
import datetime as dt
import json
import math
import re
from pathlib import Path
from zoneinfo import ZoneInfo
import swisseph as swe
from scipy.optimize import brentq

SIGNS = 'Aries Taurus Gemini Cancer Leo Virgo Libra Scorpio Sagittarius Capricorn Aquarius Pisces'.split()
BODIES = [(n, i) for i, n in enumerate('Sun Moon Mercury Venus Mars Jupiter Saturn Uranus Neptune Pluto'.split())] + [('North Node (mean)', swe.MEAN_NODE)]
ASPECTS = [(0,'Conjunction',8),(60,'Sextile',4),(90,'Square',6),(120,'Trine',6),(180,'Opposition',8)]
FLAGS = swe.FLG_MOSEPH | swe.FLG_SPEED
UTC = dt.timezone.utc
KEYS = {'birth_date','birth_time','birthplace','latitude','longitude','timezone','utc_offset','uncertainty_minutes','transit_start','transit_end','output_language'}

def validate(x):
    if not isinstance(x,dict) or set(x)!=KEYS:
        raise ValueError(f'Exact input fields required. Missing: {KEYS-set(x) if isinstance(x,dict) else KEYS}; unknown: {set(x)-KEYS if isinstance(x,dict) else set()}')
    for key in ('birthplace','timezone','output_language'):
        if not isinstance(x[key],str) or not x[key].strip(): raise ValueError(f'{key} must be nonempty')
    for key,limit in [('latitude',90),('longitude',180)]:
        v=x[key]
        if type(v) not in (int,float) or not math.isfinite(v) or abs(v)>limit: raise ValueError(f'Invalid {key}')
    if abs(x['latitude'])>=66: raise ValueError('This Placidus-only implementation excludes polar latitudes (absolute latitude >= 66 degrees). No silent substitution.')
    u=x['uncertainty_minutes']
    if type(u) is not int or not 0<=u<=180: raise ValueError('uncertainty_minutes must be an integer 0–180; 0 means explicitly declared exact')
    for key in ('birth_date','transit_start','transit_end'):
        if not isinstance(x[key],str) or not re.fullmatch(r'[0-9]{4}-[0-9]{2}-[0-9]{2}',x[key]): raise ValueError(f'{key} must be YYYY-MM-DD')
    for key,pattern in [('birth_time',r'([01][0-9]|2[0-3]):[0-5][0-9](:[0-5][0-9])?'),('utc_offset',r'[+-][0-9]{2}:[0-5][0-9](:[0-5][0-9])?')]:
        if not isinstance(x[key],str) or not re.fullmatch(pattern,x[key]): raise ValueError(f'Invalid {key} format')
    birth=dt.datetime.fromisoformat(x['birth_date']+'T'+x['birth_time']+x['utc_offset'])
    if birth.tzinfo is None: raise ValueError('Explicit UTC offset required')
    if not 1800<=birth.year<=2399: raise ValueError('Supported birth years: 1800–2399')
    z=ZoneInfo(x['timezone']); back=birth.astimezone(z)
    if back.replace(tzinfo=None)!=birth.replace(tzinfo=None) or back.utcoffset()!=birth.utcoffset():
        raise ValueError('Birth time/offset conflicts with IANA timezone; resolve ambiguous or nonexistent civil time explicitly')
    a,b=(dt.date.fromisoformat(x[k]) for k in ('transit_start','transit_end'))
    if not dt.date(1800,1,1)<=a<b<=dt.date(2400,1,1) or (b-a).days>3660: raise ValueError('Transit window must be increasing, at most 10 years, within 1800–2399')
    if a<birth.date(): raise ValueError('Transit start cannot precede birth date')
    return birth,z,a,b

def jd(t):
    t=t.astimezone(UTC); return swe.julday(t.year,t.month,t.day,t.hour+t.minute/60+(t.second+t.microsecond/1e6)/3600,swe.GREG_CAL)

def position(lon):
    m=round(lon*60)%21600; return {'sign':SIGNS[m//1800], 'degree':(m%1800)//60, 'minute':m%60}

def angular(a,b): return abs((a-b+180)%360-180)

def chart(t,lat,lon):
    j=jd(t); cusps,angles=swe.houses(j,lat,lon,b'P'); planets=[]
    for name,i in BODIES:
        v,flag=swe.calc_ut(j,i,FLAGS)
        if not flag & swe.FLG_MOSEPH and i!=swe.MEAN_NODE: raise RuntimeError(f'Unexpected ephemeris for {name}: {flag}')
        h=next(k+1 for k in range(12) if (v[0]-cusps[k])%360 < (cusps[(k+1)%12]-cusps[k])%360)
        planets.append({'name':name,'longitude':v[0],'latitude':v[1],'speed_deg_day':v[3],'retrograde':v[3]<0,'house':h,'position':position(v[0])})
    aspects=[]
    for i,p in enumerate(planets[:10]):
        for q in planets[i+1:10]:
            d=angular(p['longitude'],q['longitude'])
            for angle,name,limit in ASPECTS:
                if abs(d-angle)<=limit: aspects.append({'a':p['name'],'b':q['name'],'type':name,'separation':d,'exact_angle':angle,'orb':abs(d-angle),'orb_limit':limit})
    e=swe.calc_ut(j,swe.ECL_NUT,0)[0]
    return {'local_time':t.isoformat(),'utc':t.astimezone(UTC).isoformat(),'julian_day_ut':j,'delta_t_seconds':swe.deltat(j)*86400,'true_obliquity':e[0],'local_sidereal_angle':angles[2], 'ascendant':angles[0],'midheaven':angles[1],'cusps':list(cusps),'planets':planets,'aspects':sorted(aspects,key=lambda x:x['orb'])}

def transits(base,a,b):
    start,end=jd(dt.datetime.combine(a,dt.time(),UTC)),jd(dt.datetime.combine(b,dt.time(),UTC)); natal={p['name']:p['longitude'] for p in base['planets']}; hits=[]
    for body,planet,angle,label in [(swe.SATURN,'Saturn',0,'Saturn return alignment'),(swe.SATURN,'Sun',180,'Saturn opposite Sun'),(swe.JUPITER,'Sun',0,'Jupiter conjunct Sun')]:
        target=(natal[planet]+angle)%360
        def f(j): return (swe.calc_ut(j,body,FLAGS)[0][0]-target+180)%360-180
        x=start; prev=f(x); roots=[]
        while x<end:
            y=min(x+1,end); v=f(y)
            if prev==0: roots.append(x)
            elif prev*v<0 and abs(prev-v)<10: roots.append(brentq(f,x,y,xtol=1e-8))
            x,prev=y,v
        for root in roots:
            if start<=root<end:
                stamp=dt.datetime(1970,1,1,tzinfo=UTC)+dt.timedelta(days=root-2440587.5)
                hits.append({'label':label,'utc':stamp.isoformat(timespec='seconds'),'target_longitude':target,'julian_day_ut':root,'residual_deg':abs(f(root))})
    return sorted(hits,key=lambda h:h['julian_day_ut'])

def calculate(x):
    birth,z,a,b=validate(x); u=x['uncertainty_minutes']; base=chart(birth.astimezone(z),x['latitude'],x['longitude']); samples=[]
    for m in range(-u,u+1):
        t=(birth.astimezone(UTC)+dt.timedelta(minutes=m)).astimezone(z)
        samples.append({'offset_minutes':m,**chart(t,x['latitude'],x['longitude'])})
    return {'schema_version':'1.0','inputs':x,'method':{'ephemeris':'Swiss Ephemeris / Moshier','version':swe.version,'zodiac':'tropical','houses':'Placidus','coordinates':'apparent geocentric','node':'mean','aspect_orbs':ASPECTS,'transit_window':'UTC start inclusive, end exclusive','transit_limitation':'Daily sign-change brackets may miss tangencies or very close multiple crossings; selected alignments only.'},'base':base,'samples':samples,'transits':transits(base,a,b)}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--input',required=True,type=Path);p.add_argument('--output',required=True,type=Path);args=p.parse_args()
    try:
        result=calculate(json.loads(args.input.read_text(encoding='utf-8')))
        args.output.parent.mkdir(parents=True,exist_ok=True);args.output.write_text(json.dumps(result,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf-8')
    except (ValueError,TypeError,KeyError,RuntimeError,swe.Error,OSError) as exc: p.error(str(exc))
if __name__=='__main__': main()
