# 使い方: npm i three@0.160.0 @fontsource/m-plus-rounded-1c && pip install fonttools brotli && python3 src/build.py 2026-12-31
import base64,subprocess,sys,json,os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'
src=open(R+'src/index.html').read()
ver=sys.argv[1]
three=open(R+'node_modules/three/build/three.min.js').read(); assert '</script' not in three.lower()
chars=''.join(sorted({c for c in src if ord(c)>0x7f}|set('0123456789')))
open('/tmp/c.txt','w').write(chars)
css=''
D=R+'node_modules/@fontsource/m-plus-rounded-1c/files/m-plus-rounded-1c-%s-%d-normal.woff2'
for w in(500,800,900):
    for sub in('latin','japanese'):
        a=['pyftsubset',D%(sub,w),'--flavor=woff2','--layout-features=','--output-file=/tmp/o.woff2']
        a+=['--unicodes=U+20-7E'] if sub=='latin' else ['--text-file=/tmp/c.txt']
        subprocess.run(a,check=True)
        b=base64.b64encode(open('/tmp/o.woff2','rb').read()).decode()
        r='U+20-7E' if sub=='latin' else 'U+80-FFFF'
        css+="@font-face{font-family:'M PLUS Rounded 1c';font-weight:%d;src:url(data:font/woff2;base64,%s) format('woff2');unicode-range:%s}\n"%(w,b,r)
def one(a,b):
    global src
    assert src.count(a)==1,a; src=src.replace(a,b)
i=src.index('<link href="https://fonts.googleapis');j=src.index('>',i)+1
src=src[:i]+'''<meta name="robots" content="noindex,nofollow"><meta name="theme-color" content="#1c2b4d">
<link rel="manifest" href="manifest.webmanifest"><link rel="icon" href="icon-192.png">
<style>
'''+css+'</style>'+src[j:]
one('<script src="https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.min.js"></script>','<script>\n'+three+'\n</script>')
one('<h2>うごきの計測</h2>','<h2>うごきの計測</h2><p>このゲームの版：'+ver+'</p>')
one('</body></html>',open(R+'src/update.html').read().replace('@VER@',json.dumps(ver,ensure_ascii=False))+'</body></html>')
json.dump({'v':ver},open(R+'version.json','w'),ensure_ascii=False)
assert 'https://cdn' not in src and 'googleapis' not in src
open(R+'index.html','w').write(src)
json.dump({"name":"ひとあつめるゲーム","short_name":"ひとあつめる","lang":"ja","id":"./","start_url":"./","scope":"./","display":"fullscreen","display_override":["fullscreen","standalone"],"orientation":"landscape","background_color":"#8a90a4","theme_color":"#1c2b4d","icons":[{"src":"icon-192.png","sizes":"192x192","type":"image/png"},{"src":"icon-512.png","sizes":"512x512","type":"image/png","purpose":"any"},{"src":"icon-512.png","sizes":"512x512","type":"image/png","purpose":"maskable"}]},open(R+'manifest.webmanifest','w'),ensure_ascii=False,indent=1)
open(R+'sw.js','w').write('''// ネットがあれば最新版、なければ保存済みの版で遊ぶ
const BOX='hito-1',FILES=['./','manifest.webmanifest','icon-192.png','icon-512.png'];
self.addEventListener('install',e=>e.waitUntil(caches.open(BOX).then(c=>c.addAll(FILES)).then(()=>self.skipWaiting())));
self.addEventListener('activate',e=>e.waitUntil(self.clients.claim()));
self.addEventListener('fetch',e=>{const q=e.request;if(q.method!=='GET'||new URL(q.url).origin!==location.origin)return;
  if(q.url.includes('version.json')||q.cache==='no-store')return;            // 更新の確認は、いつもネットに聞く
  const key=q.mode==='navigate'?'./':q;
  const net=fetch(q,{cache:'no-cache'}).then(async r=>{if(r.ok&&!r.redirected)await(await caches.open(BOX)).put(key,r.clone());return r});
  const late=new Promise(r=>setTimeout(r,4000)).then(()=>caches.match(key)).then(r=>r||net);
  e.waitUntil(net.catch(()=>{}));
  e.respondWith(Promise.race([net,late]).catch(async()=>await caches.match(key)||Response.error()))});
''')
