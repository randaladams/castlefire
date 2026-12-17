# Plays full matches with simulated remote presses. Needs: pip install playwright
from playwright.sync_api import sync_playwright
import json, os, base64
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT); os.makedirs('shots',exist_ok=True)
font=base64.b64encode(open('font/caveat-brush-latin-400-normal.woff2','rb').read()).decode()
open('shots/page.html','w').write(open('app/game.html').read().replace('__FONT__',font))
STATS='''()=>{const T=TV._t,out={};const fly=(s,a,q,h)=>{const o=T.launch(s,a,q);let r;while(!r){T.step(o,h);r=T.check(o)}return [r,o]};
 let ok=0,n=0;for(let i=0;i<25;i++){T.newGame();const s=T.sides();
  for(const low of [0,1]){if(low)for(const z of s){z.blocks=z.blocks.filter(q=>q.r<1);}
   for(const w of [-10,10])for(const d of [0,1]){T.set({wind:w});let hit=0;for(let a=40;a<=82&&!hit;a+=2)for(let q=40;q<=100&&!hit;q++){const [r]=fly(s[d],a,q,1/60);if(r.type=='castle'&&r.s===s[1-d])hit=1}n++;ok+=hit}}}
 out.solvable=ok+'/'+n;
 const cnt=[];for(let i=0;i<60;i++){T.newGame();T.set({diff:2,round:9});let k=0,m=0;while(T.damage(T.sides()[0])<76&&m++<60){const p=T.plan(),[r,o]=fly(T.sides()[1],p.a,p.p,1/120);if(r.type=='castle'&&r.s===T.sides()[0]){k++;T.breakBlocks(r.s,o.x,o.y,true);T.drop(r.s)}}cnt.push(k)}
 cnt.sort((a,b)=>a-b);out.directHitsToFall={min:cnt[0],median:cnt[30],max:cnt[59]};
 for(const d of [0,1,2])out['cpuHit'+d]=[0,1,2,4,7].map(rd=>{let h=0;for(let i=0;i<80;i++){T.newGame();T.newWind();T.set({diff:d,round:rd});const m=T.plan(),[r]=fly(T.sides()[1],m.a,m.p,1/120);if(r.type=='castle'&&r.s===T.sides()[0])h++}return Math.round(h/.8)+'%'});
 T.newGame();const t0=performance.now();T.plan();out.planMs=Math.round(performance.now()-t0);T.set({diff:1});return out}'''
AIM='''(off)=>{const T=TV._t,s=T.sides();let b=null;for(let a=45;a<=81;a+=3)for(let q=40;q<=100;q++){const o=T.launch(s[0],a,q);let r;while(!r){T.step(o,1/120);r=T.check(o)}if(r.type=='castle'&&r.s===s[1]){const d=Math.abs(o.x-s[1].x);if(!b||d<b.d)b={a,q,d}}}return b?{a:b.a,q:Math.min(100,b.q+off)}:{a:60,q:75}}'''
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':1280,'height':720})
    errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('file://'+ROOT+'/shots/page.html'); pg.wait_for_timeout(900)
    pk=lambda:pg.evaluate('TV.peek()'); shot=lambda n:pg.screenshot(path=f'shots/{n}.png'); key=pg.keyboard.press
    shot('1title'); key('Enter'); pg.wait_for_timeout(500); shot('2aim')
    key('Escape'); assert pk()['state']=='pause'; key('Escape'); assert pk()['state']=='aim'
    print(json.dumps(pg.evaluate(STATS)))
    for match,off in enumerate([0,3,15]):
        key('Escape')
        while pk()['state']!='title':
            if pk()['state']=='pause': key('ArrowDown'); key('Enter')
            else: key('Escape')
            pg.wait_for_timeout(60)
        key('Enter'); games=0; snap=0
        for k in range(20000):
            s=pk()
            if s['state']=='aim':
                a=pg.evaluate(AIM,off if s['shots']%3 else 0 if match<2 else 15)
                while pk()['ang']!=a['a']: key('ArrowUp' if pk()['ang']<a['a'] else 'ArrowDown')
                while pk()['pow']!=a['q']: key('ArrowRight' if pk()['pow']<a['q'] else 'ArrowLeft')
                key('Enter')
            if s['state']=='after' and match==0 and snap<6 and max(s['dmg'])>15: snap+=1; pg.wait_for_timeout(120); shot(f'hit{snap}')
            if s['state']=='over':
                games+=1; print('match',match,'game',s['game'],'dmg',s['dmg'],'shots',s['shots'],'score',s['score'],'done',s['match'])
                pg.wait_for_timeout(1300); shot(f'over{match}_{games}'); key('Enter')
                assert pk()['state'] in('aim','cpu')
                if s['match']: break
            pg.evaluate("for(let i=0;i<6;i++)TV._t.tick(1/60)")
    print('wins',pk()['wins'],'errors',errs); b.close()
