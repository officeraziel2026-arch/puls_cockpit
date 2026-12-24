"""Nachgebaute Antworten von Google Gemini und Open Food Facts, nach den echten Formaten."""
import json,asyncio
CORS={'access-control-allow-origin':'*','access-control-allow-headers':'*','access-control-allow-methods':'*'}
class AI:
    """mode: ok | badkey | badkeyAQ | quota_day | quota_min | region | down | offline | blocked | garbage"""
    def __init__(s): s.mode='ok';s.calls=[];s.reply=None;s.quota=set();s.gemma='ok';s.denied=set();s.voll=0;s.keys=None;s.gesehen=[];s.lahm={}
    async def route(s,r):
        q=r.request;u=q.url
        if q.method=='OPTIONS': return await r.fulfill(status=204,headers=CORS)
        J=lambda st,o:r.fulfill(status=st,headers=CORS,content_type='application/json',body=json.dumps(o))
        if s.mode=='offline': return await r.abort('internetdisconnected')
        key=q.headers.get('x-goog-api-key','');s.gesehen.append(key)
        if s.keys is not None and key not in s.keys: return await J(400,{'error':{'code':400,'message':'API key not valid. Please pass a valid API key.','status':'INVALID_ARGUMENT','details':[{'@type':'type.googleapis.com/google.rpc.ErrorInfo','reason':'API_KEY_INVALID','domain':'googleapis.com'}]}})
        if s.mode=='badkey': return await J(400,{'error':{'code':400,'message':'API key not valid. Please pass a valid API key.','status':'INVALID_ARGUMENT','details':[{'@type':'type.googleapis.com/google.rpc.ErrorInfo','reason':'API_KEY_INVALID','domain':'googleapis.com'}]}})
        if s.mode=='badkeyAQ': return await J(401,{'error':{'code':401,'message':'Request had invalid authentication credentials.','status':'UNAUTHENTICATED'}})
        if '/models?' in u: return await J(200,{'models':[{'name':'models/'+n,'supportedGenerationMethods':['generateContent','countTokens'],'outputTokenLimit':32768 if 'gemma' in n else 65536} for n in('gemini-4-carbon','gemini-2.5-flash','gemini-helium','gemini-4-helium','gemini-flash-latest','gemini-4-hydrogen','gemma-3-27b-it','gemma-4-26b-a4b-it','gemma-4-31b-it','gemini-3.6-flash','gemini-3.8-flash','gemini-3.8-pro','gemini-3.5-flash-lite','gemini-embedding-001','gemini-3.8-flash-image')]})
        model=u.split('/models/')[1].split(':')[0];body=json.loads(q.post_data);s.calls.append((model,body))
        if s.mode=='region': return await J(400,{'error':{'code':400,'message':'User location is not supported for the API use.','status':'FAILED_PRECONDITION'}})
        if model in s.lahm: await asyncio.sleep(s.lahm[model])
        if model in s.denied: return await J(403,{'error':{'code':403,'message':'Permission denied on the service.','status':'PERMISSION_DENIED','details':[{'@type':'type.googleapis.com/google.rpc.ErrorInfo','reason':'ACCESS_DENIED','domain':'googleapis.com','metadata':{'service':'generativelanguage.googleapis.com'}}]}})
        if s.voll>0: s.voll-=1;return await J(503,{'error':{'code':503,'message':'The model is overloaded. Please try again later.','status':'UNAVAILABLE'}})
        if s.mode=='down': return await J(503,{'error':{'code':503,'message':'The model is overloaded. Please try again later.','status':'UNAVAILABLE'}})
        if s.mode=='quota_day' or model in s.quota: return await J(429,{'error':{'code':429,'message':'You exceeded your current quota','status':'RESOURCE_EXHAUSTED','details':[{'@type':'type.googleapis.com/google.rpc.QuotaFailure','violations':[{'quotaId':'GenerateRequestsPerDayPerProjectPerModel-FreeTier'}]},{'@type':'type.googleapis.com/google.rpc.RetryInfo','retryDelay':'33s'}]}})
        if model.startswith('gemma'):
            if 'responseMimeType' in body['generationConfig']: return await J(400,{'error':{'code':400,'message':'JSON mode is not enabled for models/'+model,'status':'INVALID_ARGUMENT'}})
            if s.gemma=='bad' or s.gemma=='nothink' and ('thinkingConfig' in body['generationConfig'] or 'systemInstruction' in body): return await J(400,{'error':{'code':400,'message':'Unknown name "thinkingLevel"','status':'INVALID_ARGUMENT'}})
        t=s.reply(body) if callable(s.reply) else (s.reply if s.reply is not None else 'OK')
        if s.mode=='blocked': return await J(200,{'promptFeedback':{'blockReason':'SAFETY'}})
        if s.mode=='garbage': t='Hier ist leider kein JSON'
        if 'streamGenerateContent' in u:
            parts=[t[i:i+25] for i in range(0,len(t),25)];b=''.join('data: '+json.dumps({'candidates':[{'content':{'role':'model','parts':[{'text':p}]},'index':0}]})+'\r\n\r\n' for p in parts)
            return await r.fulfill(status=200,headers={**CORS,'content-type':'text/event-stream'},body=b)
        await J(200,{'candidates':[{'content':{'role':'model','parts':[{'text':'ich denke','thought':True},{'text':t}]},'finishReason':'STOP','index':0}],'usageMetadata':{}})
PROD={'code':'4008400404127','product_name':'Nuss-Nougat-Creme','product_name_de':'Nuss-Nougat-Creme','brands':'Ferrero, Nutella','serving_quantity':15,'nutriments':{'energy-kcal_100g':539,'fat_100g':30.9,'saturated-fat_100g':10.6,'carbohydrates_100g':57.5,'sugars_100g':56.3,'proteins_100g':6.3,'salt_100g':0.107,'sodium_100g':0.0428}}
class OFF:
    def __init__(s): s.mode='ok';s.calls=[]
    async def route(s,r):
        u=r.request.url;s.calls.append(u);J=lambda st,o:r.fulfill(status=st,headers=CORS,content_type='application/json',body=json.dumps(o))
        if s.mode=='offline': return await r.abort('internetdisconnected')
        if 'search.openfoodfacts.org' in u:
            return await J(200,{'hits':[{'code':'4002334113032','product_name':'Skyr Natur','brands':['xx:arla'],'nutriments':{'energy-kcal_100g':63,'fat_100g':0.2,'carbohydrates_100g':4,'proteins_100g':10.6,'salt_100g':0.12},'serving_quantity':'150'},{'code':'4000521006112','product_name_de':'High Protein Pudding Schoko','product_name':'High Protein Pudding','brands':['dr-oetker'],'nutriments':{'energy_100g':322,'fat_100g':1.5,'carbohydrates_100g':5.5,'proteins_100g':10}},{'code':'1','product_name':'Kaputt','brands':[],'nutriments':{}},{'code':'2','product_name':'Falsche Angaben','brands':['x'],'nutriments':{'energy-kcal_100g':500,'fat_100g':1,'carbohydrates_100g':5,'proteins_100g':10}},{'code':'3','product_name':'Skyr Vanille','brands':['arla'],'nutriments':{'energy-kcal_100g':80,'fat_100g':0.2,'carbohydrates_100g':9,'proteins_100g':9}}]})
        if PROD['code'] in u: return await J(200,{'status':1,'code':PROD['code'],'product':PROD})
        return await J(404,{'status':0,'status_verbose':'product not found'})
FOOD=json.dumps({"gericht":"Hähnchen mit Reis und Brokkoli","komponenten":[{"name":"Hähnchenbrust","db":None,"ml":140,"gramm":150,"sicherheit":"hoch","etikett":False,"pro100":{"kcal":140,"prot":30,"fat":2,"carb":0}},{"name":"Reis gekocht","db":0,"ml":220,"gramm":180,"sicherheit":"mittel","etikett":False,"pro100":None},{"name":"Brokkoli gekocht","db":None,"ml":200,"gramm":120,"sicherheit":"niedrig","etikett":False,"pro100":{"kcal":32,"prot":3,"fat":0.4,"carb":3}},{"name":"Zauberpulver","db":None,"gramm":10,"sicherheit":"niedrig","etikett":False,"pro100":{"kcal":350,"prot":0,"fat":0,"carb":85}}],"hinweis":"Öl ist schwer zu sehen."})
