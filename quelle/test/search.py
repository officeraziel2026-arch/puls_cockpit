import asyncio,sys;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from base import *
Q='''apfel|banane|ei|eier|rührei|spiegelei|milch|hafermilch|brot|vollkornbrot|brötchen|toast|butter|gouda|mozzarella|quark|magerquark|skyr|joghurt|haferflocken|müsli|reis|nudeln|spaghetti bolognese|kartoffeln|pommes|bratkartoffeln|hähnchenbrust|hähnchen|putenbrust|rinderhack|hackfleisch|schnitzel|currywurst|döner|pizza|burger|lachs|thunfisch|garnelen|tofu|linsen|kichererbsen|brokkoli|spinat|tomate|gurke|paprika|möhre|avocado|zwiebel|salat|kaffee|cappuccino|latte macchiato|cola|cola zero|bier|wein|wasser|orangensaft|apfelschorle|schokolade|nutella|chips|gummibärchen|eis|kuchen|nüsse|mandeln|walnuss|erdnussbutter|olivenöl|zucker|honig|marmelade|whey|proteinpulver|süßkartoffel|gulasch|sauerkraut|leberwurst|salami|schinken|frikadelle|suppe|gemüsesuppe|kürbis|himbeeren|heidelbeeren|erdbeeren|weintrauben|mango|ananas|hüttenkäse|parmesan|feta|sahne|ketchup|mayonnaise|senf|knäckebrot|croissant|brezel|lasagne|käsespätzle|maultaschen|sushi|wrap|falafel|hummus|couscous|bulgur|quinoa|hirse|bananne|brokoli|joghrt|tomatensoße|pesto|grießbrei|milchreis|pfannkuchen|waffel|donut|energy drink|glühwein|lebkuchen|spekulatius|rotkohl|knödel|gans|ente|hirschgulasch|putenschnitzel|rinderhackfleisch|kartoffelgratin|tomatensalat|hähnchensalat|apfelpfannkuchen|gemüselasagne|schweinefilet|kürbissuppe|linsencurry|quarkbrötchen|haferkekse|bananenbrot|eiersalat|xyzquatsch'''.split('|')
async def main():
    server()
    async with async_playwright() as p:
        b,c,e=await ctx(p);pg=await c.new_page();await c.add_init_script(seed_js(mkseed(days=0)));await pg.goto('http://localhost:8765/test/');await pg.wait_for_timeout(500)
        await pg.evaluate("__T('blsLoad()')");await pg.wait_for_timeout(1200)
        for q in Q:
            r=await pg.evaluate("q=>{const t=performance.now(),r=__T('search')(q,5);return[r.map(f=>f.n+' ('+Math.round(f.v[0])+', '+f.pl+' '+f.pg+'g'+(DBx(f)?'':' BLS')+')').slice(0,4),Math.round(performance.now()-t)];function DBx(f){return __T('DB').includes(f)}}",q)
            print(f"{q:20s} {r[1]:3d}ms ",' | '.join(r[0]) or '— NICHTS —')
        await b.close()
asyncio.run(main())
