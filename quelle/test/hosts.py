"""Verhält sich wie Cloudflare Pages (leitet .html um, unbekannte Pfade -> index.html) und wie GitHub Pages (Unterordner). Offline-Start in beiden Browser-Kernen."""
import asyncio,sys,os,threading,http.server,socketserver,functools,hashlib;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from base import *
ROOT=__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))+'/app/';bad=[]
def ok(n,c,x=''): print(('ok  ' if c else 'FEHLER'),n,x if not c else '');(bad.append(n) if not c else None)
MT={'.html':'text/html; charset=utf-8','.js':'application/javascript','.wasm':'application/wasm','.json':'application/json','.woff2':'font/woff2','.png':'image/png','.webmanifest':'application/manifest+json','.md':'text/markdown'}
class H(http.server.BaseHTTPRequestHandler):
    kind='cf';root=ROOT
    def log_message(s,*a): pass
    def do_GET(s):
        p=s.path.split('?')[0]
        if s.kind=='gh':
            if not p.startswith('/puls-cockpit/'): return s.out(404,b'nf','text/html')
            p='/'+p[len('/puls-cockpit/'):]
        if s.kind=='cf' and p.endswith('.html'):
            t=p[:-10] if p.endswith('/index.html') else p[:-5];s.send_response(308);s.send_header('Location',t or '/');s.send_header('Content-Length','0');s.end_headers();return
        f=s.root+(p.lstrip('/') or 'index.html')
        if not os.path.isfile(f):
            if s.kind=='cf': f=s.root+'index.html'
            else: return s.out(404,b'nf','text/html')
        d=open(f,'rb').read();e='"'+hashlib.md5(d).hexdigest()+'"'
        if s.headers.get('If-None-Match')==e: s.send_response(304);s.send_header('ETag',e);s.end_headers();return
        s.out(200,d,MT.get(os.path.splitext(f)[1],'application/octet-stream'),e)
    def out(s,c,d,t,e=None):
        s.send_response(c);s.send_header('Content-Type',t);s.send_header('Content-Length',str(len(d)));s.send_header('Cache-Control','public, max-age=0, must-revalidate')
        if e: s.send_header('ETag',e)
        s.end_headers();s.wfile.write(d)
class S(socketserver.ThreadingMixIn,http.server.HTTPServer): daemon_threads=True;allow_reuse_address=True
def serve(kind,port,root=ROOT):
    h=type('X',(H,),{'kind':kind,'root':root});s=S(('127.0.0.1',port),h);threading.Thread(target=s.serve_forever,daemon=True).start();return s
async def main():
    async with async_playwright() as p:
        for eng in('chromium','webkit'):
            for i,(kind,path) in enumerate((('cf','/'),('gh','/puls-cockpit/'))):
                port=8800+(10 if eng=='webkit' else 0)+i;s=serve(kind,port);U=f'http://localhost:{port}{path}';n=f'{eng} {kind}: '
                b,c,e=await ctx(p,eng,sw='allow',perms=[]);pg=await c.new_page();await pg.goto(U)
                for _ in range(60):
                    k=await pg.evaluate("caches.keys().then(async k=>{if(!k.length)return 0;const c=await caches.open(k[0]);return (await c.keys()).length})")
                    if k>=11: break
                    await pg.wait_for_timeout(200)
                ok(n+'alles im Offline-Speicher',k==12,k);await pg.wait_for_timeout(500);await pg.reload();await pg.wait_for_timeout(700);ok(n+'läuft',await pg.is_visible('#obS h1'))
                s.shutdown();s.server_close();await pg.close();pg=await c.new_page()
                try: await pg.goto(U,timeout=8000);await pg.wait_for_timeout(900);v=await pg.is_visible('#obS h1')
                except Exception as x: v=False;print('   ',str(x)[:160])
                ok(n+'startet ohne Server',v)
                if v:
                    ok(n+'Schriften da',await pg.evaluate("document.fonts.ready.then(()=>document.fonts.check('16px \"Instrument Sans\"'))"));ok(n+'Lebensmittel-Datenbank offline',await pg.evaluate("fetch('bls.json').then(r=>r.json()).then(j=>j.n.length)")==7140)
                    try: await pg.goto(U+'#essen',timeout=6000);ok(n+'Kurzbefehl-Adresse offline',True)
                    except Exception as x: ok(n+'Kurzbefehl-Adresse offline',False,str(x)[:100])
                print('   Fehler:',[x for x in e if 'Failed to load' not in x and 'Could not connect' not in x][:4]);await b.close()
    print('FEHLER:',bad)
if __name__=="__main__": asyncio.run(main())
