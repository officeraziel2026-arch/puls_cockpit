"""Nachgebaute Google Health API v4 und OAuth, streng nach dem Discovery-Dokument: unbekannte Pfade, Filter oder Felder fallen auf."""
import json,datetime as dt,hashlib,base64,urllib.parse as up,random
from mock import CORS
D=json.load(open(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/fixtures/disc.json',encoding='utf-8'))
class GHM:
    def __init__(s,now=None,days=60):
        s.now=now or dt.datetime.now();s.mode='ok';s.puls=None;s.calls=[];s.tokens=0;s.auth=None;s.code='4/0Atest-code_abc';s.valid={'at1'};s.rt='1//rt-test';s.revoked=False;s.bad=[];R=random.Random(3);s.days={}
        for n in range(days,-1,-1):
            d=(s.now-dt.timedelta(days=n)).date();s.days[d]=dict(rhr=52+R.randint(0,6),hrv=45+R.random()*20,asleep=390+R.randint(0,80),bed=(23,R.randint(0,50)),steps=5000+R.randint(0,7000),z=[R.randint(20,80),R.randint(5,45),R.randint(0,25),R.randint(0,5)],kcal=2500+R.randint(0,600),br=14+R.random(),ox=96+R.random(),tp=34+R.random()*.4)
        t=s.now.date();s.ex=[dict(name='run1',d=t,h=(7,30),dur=2700,type='RUNNING',dn='Morgenlauf',hr=151,kcal=520.4,mm=8123456,z=[300,600,1500,300]),dict(name='gym1',d=t-dt.timedelta(days=1),h=(18,5),dur=3600,type='STRENGTH_TRAINING',dn='Krafttraining',hr=118,kcal=310.2,mm=None,z=[1200,1500,300,0]),dict(name='sauna1',d=t-dt.timedelta(days=1),h=(20,0),dur=1200,type='SAUNA',dn='Sauna',hr=110,kcal=60,mm=None,z=None),dict(name='pad1',d=t-dt.timedelta(days=3),h=(19,0),dur=5400,type='PADEL',dn='Padel',hr=139,kcal=800,mm=5000000,z=None)]
        s.w=[(t-dt.timedelta(days=2),80400),(t,80150)]
    def cd(s,d,h=None,m=0): o={'date':{'year':d.year,'month':d.month,'day':d.day}};return {**o,'time':{'hours':h,'minutes':m}} if h is not None else o
    async def route(s,r):
        q=r.request;u=up.urlparse(q.url);P=u.path;Q=dict(up.parse_qsl(u.query));J=lambda st,o:r.fulfill(status=st,headers=CORS,content_type='application/json',body=json.dumps(o))
        if q.method=='OPTIONS': return await r.fulfill(status=204,headers=CORS)
        if s.mode=='offline': return await r.abort('internetdisconnected')
        if u.netloc=='accounts.google.com':
            s.auth=Q;back=Q['redirect_uri']+('&' if '?' in Q['redirect_uri'] else '?')+up.urlencode({'state':Q['state'],'code':s.code,'scope':Q['scope']})
            if s.mode=='deny': back=Q['redirect_uri']+'?'+up.urlencode({'state':Q['state'],'error':'access_denied'})
            return await r.fulfill(status=200,content_type='text/html',body=f'<script>location.replace({json.dumps(back)})</script>')
        if P=='/revoke': s.revoked=True;return await J(200,{})
        if P=='/token':
            b=dict(up.parse_qsl(q.post_data));s.calls.append(('token',b))
            if b.get('client_secret')!='GOCSPX-geheim123': return await J(401,{'error':'invalid_client'})
            if b['grant_type']=='authorization_code':
                ch=base64.urlsafe_b64encode(hashlib.sha256(b['code_verifier'].encode()).digest()).rstrip(b'=').decode()
                if b['code']!=s.code or ch!=s.auth['code_challenge'] or b['redirect_uri']!=s.auth['redirect_uri']: return await J(400,{'error':'invalid_grant'})
            elif s.mode=='expired' or b.get('refresh_token')!=s.rt: return await J(400,{'error':'invalid_grant','error_description':'Token has been expired or revoked.'})
            s.tokens+=1;t='at%d'%s.tokens;s.valid={t};o={'access_token':t,'expires_in':3599,'token_type':'Bearer','scope':s.auth['scope'] if s.auth else ''}
            if b['grant_type']=='authorization_code': o['refresh_token']=s.rt
            return await J(200,o)
        s.calls.append((q.method,P,Q,q.post_data));at=(q.headers.get('authorization') or '').replace('Bearer ','')
        if at not in s.valid: return await J(401,{'error':{'code':401,'status':'UNAUTHENTICATED'}})
        if s.mode=='disabled': return await J(403,{'error':{'code':403,'message':'Google Health API has not been used in project 123 before or it is disabled.','status':'PERMISSION_DENIED','details':[{'reason':'SERVICE_DISABLED'}]}})
        if s.mode=='unlinked': return await J(400,{'error':{'code':400,'message':'Account not linked','details':[{'reason':'ACCOUNT_NOT_LINKED'}]}})
        if P=='/v4/users/me/identity': return await J(200,{'name':'users/123/identity','healthUserId':'123'})
        assert P.startswith('/v4/users/me/dataTypes/'),P;typ,rest=P[len('/v4/users/me/dataTypes/'):].split('/',1);snake=typ.replace('-','_');cam=''.join(w if i==0 else w[0].upper()+w[1:] for i,w in enumerate(typ.split('-')))
        if cam not in D['schemas']['DataPoint']['properties'] and typ!='total-calories': s.bad.append('unbekannter Datentyp '+typ);return await J(400,{'error':{'code':400}})
        if rest in('dataPoints','dataPoints:reconcile'):
            f=Q.get('filter','');import re;m=re.fullmatch(r'([a-z0-9_.]+) >= "(\d{4}-\d\d-\d\d)"',f)
            daily=typ.startswith('daily-');exp=snake+('.date' if daily else '.interval.civil_end_time' if typ=='sleep' else '.interval.civil_start_time' if typ=='exercise' else '.sample_time.civil_time')
            if not m or m[1]!=exp: s.bad.append('Filter '+f+' erwartet '+exp);return await J(400,{'error':{'code':400,'message':'invalid filter'}})
            if typ in('sleep','exercise') and int(Q.get('pageSize',25))>25: s.bad.append('pageSize '+typ)
            a=dt.date.fromisoformat(m[2]);L=[]
            for d,v in s.days.items():
                if d<a: continue
                if typ=='daily-heart-rate-variability': L.append({'dailyHeartRateVariability':{'date':s.cd(d)['date'],'averageHeartRateVariabilityMilliseconds':v['hrv'],'entropy':2.1,'nonRemHeartRateBeatsPerMinute':'51'}})
                if typ=='daily-resting-heart-rate': L.append({'dailyRestingHeartRate':{'date':s.cd(d)['date'],'beatsPerMinute':str(v['rhr'])}})
                if typ=='daily-respiratory-rate': L.append({'dailyRespiratoryRate':{'date':s.cd(d)['date'],'breathsPerMinute':v['br']}})
                if typ=='daily-oxygen-saturation': L.append({'dailyOxygenSaturation':{'date':s.cd(d)['date'],'averagePercentage':v['ox']}})
                if typ=='daily-sleep-temperature-derivations': L.append({'dailySleepTemperatureDerivations':{'date':s.cd(d)['date'],'nightlyTemperatureCelsius':v['tp'],'baselineTemperatureCelsius':34.2}})
                if typ=='daily-vo2-max' and d.day%7==0: L.append({'dailyVo2Max':{'date':s.cd(d)['date'],'vo2Max':47.36,'estimated':True}})
                if typ=='sleep':
                    st=dt.datetime.combine(d-dt.timedelta(days=1),dt.time(*v['bed']));en=st+dt.timedelta(minutes=v['asleep']+40);iso=lambda x:(x-dt.timedelta(hours=1)).isoformat()+'Z'
                    L.append({'dataPointName':f'users/123/dataTypes/sleep/dataPoints/s{d}','sleep':{'type':'STAGES','interval':{'startTime':iso(st),'endTime':iso(en),'startUtcOffset':'3600s','endUtcOffset':'3600s','civilStartTime':s.cd(st.date(),st.hour,st.minute),'civilEndTime':s.cd(en.date(),en.hour,en.minute)},'metadata':{'mainSleep':True,'nap':False,'stagesStatus':'SUCCEEDED'},'summary':{'minutesAsleep':str(v['asleep']),'minutesAwake':'40','minutesInSleepPeriod':str(v['asleep']+40),'stagesSummary':[{'type':'DEEP','minutes':'75','count':'4'},{'type':'REM','minutes':'95','count':'5'},{'type':'LIGHT','minutes':str(v['asleep']-170),'count':'20'},{'type':'AWAKE','minutes':'40','count':'18'}]}}})
                    if d==s.now.date()-dt.timedelta(days=2): L.append({'dataPointName':'x/nap','sleep':{'type':'CLASSIC','interval':{'startTime':f'{d}T13:00:00Z','endTime':f'{d}T13:35:00Z','startUtcOffset':'3600s','endUtcOffset':'3600s'},'metadata':{'nap':True},'summary':{'minutesAsleep':'30'}}})
            if typ=='exercise':
                for x in s.ex:
                    if x['d']<a: continue
                    st=dt.datetime.combine(x['d'],dt.time(*x['h']));en=st+dt.timedelta(seconds=x['dur']+120);iso=lambda q:(q-dt.timedelta(hours=1)).isoformat()+'Z';ms={'averageHeartRateBeatsPerMinute':str(x['hr']),'caloriesKcal':x['kcal'],'activeZoneMinutes':'40'}
                    if x['mm']: ms['distanceMillimeters']=x['mm']
                    if x['z']: ms['heartRateZoneDurations']=dict(zip(('lightTime','moderateTime','vigorousTime','peakTime'),[f'{q}s' for q in x['z']]))
                    L.append({'dataPointName':'users/123/dataTypes/exercise/dataPoints/'+x['name'],'exercise':{'exerciseType':x['type'],'displayName':x['dn'],'activeDuration':f"{x['dur']}s",'interval':{'startTime':iso(st),'endTime':iso(en),'startUtcOffset':'3600s','endUtcOffset':'3600s','civilStartTime':s.cd(st.date(),st.hour,st.minute),'civilEndTime':s.cd(en.date(),en.hour,en.minute)},'metricsSummary':ms}})
            if typ=='weight': L=[{'name':'users/123/dataTypes/weight/dataPoints/w%d'%i,'weight':{'weightGrams':g,'sampleTime':{'physicalTime':f'{d}T06:30:00Z','utcOffset':'3600s','civilTime':s.cd(d,7,30)}}} for i,(d,g) in enumerate(s.w) if d>=a]
            n=int(Q.get('pageSize',1440));o=int(Q.get('pageToken') or 0);R={'dataPoints':L[o:o+n]}
            if o+n<len(L): R['nextPageToken']=str(o+n)
            return await J(200,R)
        b=json.loads(q.post_data)
        if rest=='dataPoints:dailyRollUp':
            g=lambda x:dt.date(x['date']['year'],x['date']['month'],x['date']['day']);a,z=g(b['range']['start']),g(b['range']['end'])
            if (z-a).days>(14 if typ=='total-calories' else 90): s.bad.append('Zeitraum zu lang '+typ);return await J(400,{'error':{'code':400}})
            L=[]
            for d,v in s.days.items():
                if a<=d<z:
                    o={'civilStartTime':s.cd(d),'civilEndTime':s.cd(d+dt.timedelta(days=1))}
                    if typ=='steps': o['steps']={'countSum':str(v['steps'])}
                    if typ=='time-in-heart-rate-zone': o['timeInHeartRateZone']={'timeInHeartRateZones':[{'heartRateZone':n,'duration':f'{m*60}s'} for n,m in zip(('LIGHT','MODERATE','VIGOROUS','PEAK'),v['z'])]}
                    if typ=='total-calories': o['totalCalories']={'kcalSum':v['kcal']+.5}
                    L.append(o)
            return await J(200,{'rollupDataPoints':L})
        if rest=='dataPoints:rollUp':
            a=dt.datetime.fromisoformat(b['range']['startTime'].replace('Z','+00:00'));z=dt.datetime.fromisoformat(b['range']['endTime'].replace('Z','+00:00'));L=[];t=a;i=0;ws=int(float(b['windowSize'].rstrip('s')))
            if ws<1 or int(b.get('pageSize',1440))>10000 or (z-a).days>14: s.bad.append('rollUp '+str(b));return await J(400,{'error':{'code':400}})
            if ws==60:
                s.min=getattr(s,'min',0)+1
                while t<z:
                    if s.puls: L.append({'startTime':t.isoformat().replace('+00:00','Z'),'endTime':(t+dt.timedelta(seconds=60)).isoformat(),'heartRate':{'beatsPerMinuteAvg':s.puls(t),'beatsPerMinuteMax':s.puls(t)+9,'beatsPerMinuteMin':60}})
                    t+=dt.timedelta(seconds=60)
                return await J(200,{'rollupDataPoints':L})
            while t<z: L.append({'startTime':t.isoformat().replace('+00:00','Z'),'endTime':(t+dt.timedelta(minutes=15)).isoformat(),'heartRate':{'beatsPerMinuteAvg':52+(i%40) if i>28 else 50+i%5,'beatsPerMinuteMax':90,'beatsPerMinuteMin':48}}) if i%17 else None;t+=dt.timedelta(minutes=15);i+=1
            return await J(200,{'rollupDataPoints':L})
        s.bad.append('Pfad '+P);await J(404,{})
