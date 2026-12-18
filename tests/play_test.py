# Plays full matches with simulated remote presses. Needs: pip install playwright
from playwright.sync_api import sync_playwright
import json, os, base64
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT); os.makedirs('shots',exist_ok=True)
font=base64.b64encode(open('font/caveat-brush-latin-400-normal.woff2','rb').read()).decode()
open('shots/page.html','w').write(open('app/game.html').read().replace('__FONT__',font))
STATS='''()=>{const T=TV._t,out={};const fly=(s,a,q,h)=>{const o=T.launch(s,a,q);let r;while(!r){T.step(o,h);r=T.check(o)}return [r,o]};
 const was=JSON.parse(JSON.stringify([T.gear(0),T.gear(1)]));
 for(let w=0;w<4;w++){const g0=T.gear(0),g1=T.gear(1);const res={};
  for(const al of [0,3]){g0.w=g1.w=w;g0.a=g1.a=al;g0.p=g1.p=0;
   if(!al){let ok=0,n=0;for(let i=0;i<24;i++){T.newGame();const s=T.sides();for(const low of [0,1]){if(low)for(const z of s)z.blocks=z.blocks.filter(q=>q.r<1);
     for(const v of [-10,10])for(const d of [0,1]){T.set({wind:v});let hit=0;for(let a=45;a<=82&&!hit;a+=2)for(let q=40;q<=100&&!hit;q++){const [r]=fly(s[d],a,q,1/60);if(r.type=='castle'&&r.s===s[1-d])hit=1}n++;ok+=hit}}}res.canReach=ok+'/'+n;}
   const cnt=[];for(let i=0;i<40;i++){T.newGame();T.set({diff:2,round:9});let k=0,m=0;while(T.damage(T.sides()[0])<76&&m++<80){const p=T.plan(),[r,o]=fly(T.sides()[1],p.a,p.p,1/120);if(r.type=='castle'&&r.s===T.sides()[0]){k++;T.breakBlocks(r.s,o.x,o.y,true,T.W[w].brk);T.drop(r.s)}}cnt.push(k)}
   cnt.sort((a,b)=>a-b);res[al?'hitsVsMaxWalls':'hitsToFall']=cnt[20];}
  g0.a=g1.a=0;let h=0;for(let i=0;i<80;i++){T.newGame();T.newWind();T.set({diff:1,round:2});const m=T.plan(),[r]=fly(T.sides()[1],m.a,m.p,1/120);if(r.type=='castle'&&r.s===T.sides()[0])h++}res.cpuHit=Math.round(h/.8)+'%';
  out[T.W[w].name]=res;}
 const sz=[];for(let c=0;c<4;c++){T.gear(0).c=c;T.gear(0).w=T.gear(1).w=2;T.gear(0).a=0;const cnt=[];for(let i=0;i<30;i++){T.newGame();T.set({diff:2,round:9});let k=0,m=0;while(T.damage(T.sides()[0])<76&&m++<80){const p=T.plan(),[r,o]=fly(T.sides()[1],p.a,p.p,1/120);if(r.type=='castle'&&r.s===T.sides()[0]){k++;T.breakBlocks(r.s,o.x,o.y,true,T.W[2].brk);T.drop(r.s)}}cnt.push(k)}cnt.sort((a,b)=>a-b);sz.push(T.sides()[0].full+' blocks: '+cnt[15]+' cannon hits')}out.castleSizes=sz;
 for(const i of [0,1])Object.assign(T.gear(i),was[i]);T.newGame();return out}'''
AIM='''()=>{const T=TV._t,s=T.sides();let b=null;for(let a=48;a<=81;a+=3)for(let q=40;q<=100;q++){const o=T.launch(s[0],a,q);let r;while(!r){T.step(o,1/120);r=T.check(o)}if(r.type=='castle'&&r.s===s[1]){const d=Math.abs(o.x-s[1].x);if(!b||d<b.d)b={a,q,d}}}return b||{a:60,q:75}}'''
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':1280,'height':720})
    errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('file://'+ROOT+'/shots/page.html'); pg.wait_for_timeout(900)
    pk=lambda:pg.evaluate('TV.peek()'); shot=lambda n:(pg.wait_for_timeout(60),pg.screenshot(path=f'shots/{n}.png')); key=pg.keyboard.press
    def keys(*k):
        for x in k: key({'U':'ArrowUp','D':'ArrowDown','L':'ArrowLeft','R':'ArrowRight','O':'Enter','B':'Escape'}[x])
    def play(limit=20000,miss=0,tag=None):
        n=0
        for k in range(limit):
            s=pk()
            if s['state']=='aim':
                a=pg.evaluate(AIM); q=min(100,a['q']+(miss if s['shots']%3 else 0))
                while pk()['ang']!=a['a']: key('ArrowUp' if pk()['ang']<a['a'] else 'ArrowDown')
                while pk()['pow']!=q: key('ArrowRight' if pk()['pow']<q else 'ArrowLeft')
                keys('O')
            if s['state']=='bird' and s['turn']==0: keys('O')
            if tag and s['state'] in('fly','after') and n<3 and k%3==2: n+=1; shot(f'{tag}_{n}')
            if s['state']=='over': return s
            pg.evaluate("for(let i=0;i<6;i++)TV._t.tick(1/60)")
    shot('title'); print(json.dumps(pg.evaluate(STATS),indent=0))
    # settings > test upgrades
    keys('D','D','D','D','O'); assert pk()['state']=='settings'; shot('settings')
    keys('D','O'); assert pk()['state']=='test'
    keys('D','R'); s=pk(); assert s['test'] and s['gear'][0]['w']==1 and s['use'][0]==1 and s['real']['gear'][0]['w']==0
    keys('R','R','R'); assert pk()['gear'][0]['w']==3
    keys('L'); assert pk()['gear'][0]['w']==2
    keys('D','R','R','D','R','D','R'); assert pk()['gear'][0]=={'w':2,'p':2,'a':1,'c':1},pk()['gear'][0]
    keys('D','R','R','D','R','D','R','R','R','D','R','R'); assert pk()['gear'][1]=={'w':2,'p':1,'a':3,'c':2},pk()['gear'][1]
    keys('D','R','R'); assert pk()['coins']==[100,100]
    keys('D','R','R'); assert pk()['kits']==[2,2]
    keys('D','R'); assert pk()['opt']['ammo']==1
    keys('D','R'); assert pk()['opt']['bird']==1; keys('D','R','R'); s=pk(); assert s['opt']['hill']==2 and s['hills'][0]>=60 and s['hills'][1]==0; shot('test2')
    keys('D','O'); assert pk()['gear'][0]=={'w':3,'p':3,'a':3,'c':3}
    keys('D','O'); assert pk()['gear']==[{'w':0,'p':0,'a':0,'c':0}]*2 and pk()['kits']==[0,0]
    keys('U','O','B'); assert pk()['state']=='settings'; keys('B'); assert pk()['state']=='title'
    # fully upgraded game, switching weapons, changing upgrades from pause
    keys('U','U','U','U','O'); assert pk()['state']=='aim' and pk()['use'][0]==3 and pk()['full'][0]>90; pg.wait_for_timeout(200)
    for w in (0,1,2,3):
        for n in range(6):
            key('w')
            if pk()['use'][0]==w and not pk()['fix'][0]: break
        assert pk()['use'][0]==w and not pk()['fix'][0]; shot(f'aim{w}')
    # repair kit: damage my castle, pick the kit, use it
    pg.evaluate('''()=>{const s=TV._t.sides()[0];TV._t.breakBlocks(s,s.x,s.gy-60,true,80);TV._t.drop(s)}''')
    b0=pk(); key('w'); assert pk()['fix'][0]; shot('repair_pick'); keys('O'); b1=pk()
    print('repair: blocks',b0['blocks'][0],'->',b1['blocks'][0],'kits',b0['kits'][0],'->',b1['kits'][0]); assert b1['blocks'][0]==b0['blocks'][0]+10 and b1['kits'][0]==b0['kits'][0]-1
    shot('repaired')
    for k in range(5000):
        if pk()['state']=='aim': break
        pg.evaluate("TV._t.tick(1/60)")
    # bird: put it on the shot's path; it should catch the shot and wait for the button
    pg.evaluate('''()=>{const T=TV._t,s=T.sides()[0],o=T.launch(s,s.ang,s.pow);let n=0;while(n++<60)T.step(o,1/120);T.setBird(o.x+170*0.5/1.15,o.y,-1)}'''); shot('bird'); keys('O')
    for k in range(400):
        pg.evaluate("TV._t.tick(1/60)"); q=pk()
        if q['state']=='bird': break
    else: raise SystemExit('bird never caught it')
    for k in range(25): pg.evaluate("TV._t.tick(1/60)")
    shot('carry'); assert pk()['bird']['carry'] and pk()['bird']['d']==1, 'bird should head for the CPU'
    keys('O'); q=pk(); assert q['state']=='fly' and q['ball']['kind']==4 and not q['bird']['carry']
    for k in range(20): pg.evaluate("TV._t.tick(1/60)")
    shot('bomb')
    for k in range(5000):
        if pk()['state']=='aim': break
        pg.evaluate("TV._t.tick(1/60)")
        st=pk()
        if st['state'] in('cpu','fly','after') and st['turn']==1 and k%40==0: shot('cpu_'+st['state'])
    print('after bird: damage',pk()['dmg'])
    keys('B','D','O'); assert pk()['state']=='test'; keys('D','L','B'); pk(); assert pk()['state']=='pause' and pk()['use'][0]==2; shot('pause')
    keys('B'); assert pk()['state']=='aim'
    keys('B','D','O','D','R','B','B'); s=play(tag='rocket'); print('test game',s['dmg'],s['earned'],'real coins',s['real']['coins']); assert s['real']['coins']==[0,0]
    # back to earned upgrades: whole campaign of matches with shopping
    pg.wait_for_timeout(1200); keys('O'); assert pk()['state']=='shop'; shot('shop_test'); keys('U','O'); keys('B','D','D','O'); assert pk()['state']=='title',pk()['state']
    keys('D','D','D','D','O','D','O','O','B','B'); s=pk(); assert not s['test'] and s['gear'][0]['w']==0 and s['state']=='title'
    keys('U','U','U','U','O')
    for g in range(9):
        s=play(miss=[4,20,0][g%3],tag=f'g{g}' if g==1 else None); pg.wait_for_timeout(1100); shot(f'over_{g}'); c=s['coins'][:]
        keys('O'); s2=pk(); assert s2['state']=='shop'
        keys('O'); bought=pk()['gear'][0]['w']
        if g%2: keys('D','O','D','O')
        shot(f'shop_{g}')
        s3=pk(); print('game',g,'hills',s['hills'],'done' if s['match'] else '','dmg',s['dmg'],'shots',s['shots'],'earned',s['earned'],'had',c,'left',s3['coins'],'me',s3['gear'][0],s3['kits'],'cpu',s3['gear'][1],s3['bought'])
        assert min(s3['coins'])>=0
        keys('B'); keys('O') if pk()['state']=='shop' else None
        assert pk()['state'] in('aim','cpu'),pk()['state']
    # ---- two players: both human, even start, winner shops first then the loser
    keys('B','D','D','O'); assert pk()['state']=='title',pk()['state']
    real0=pk()['real']['coins']; print('single-player coins before two-player:',real0)
    while pk()['menu']!=1: keys('D')
    keys('O'); s=pk(); assert s['mode']=='two' and s['gear']==[{'w':0,'p':0,'a':0,'c':0}]*2 and s['coins']==[0,0], s
    AIM2='''(t)=>{const T=TV._t,s=T.sides(),me=s[t],foe=s[1-t];let b=null;for(let a=48;a<=81;a+=3)for(let q=40;q<=100;q++){const o=T.launch(me,a,q);let r;while(!r){T.step(o,1/120);r=T.check(o)}if(r.type=='castle'&&r.s===foe){const d=Math.abs(o.x-foe.x);if(!b||d<b.d)b={a,q,d}}}return b||{a:60,q:75}}'''
    games=0; snapped=0
    for k in range(30000):
        s=pk()
        if s['state']=='aim':
            t=s['turn']; a=pg.evaluate(AIM2,t); q=min(100,a['q']+(6 if s['shots']%3==t else 0))
            if snapped<2 and t==1: pg.evaluate("for(let i=0;i<70;i++)TV._t.tick(1/60)"); shot(f'two_aim{snapped}'); snapped+=1
            while pk()['angs'][t]!=a['a']: key('ArrowUp' if pk()['angs'][t]<a['a'] else 'ArrowDown')
            while pk()['pows'][t]!=q: key('ArrowRight' if pk()['pows'][t]<q else 'ArrowLeft')
            keys('O')
        if s['state']=='bird': keys('O')
        if s['state']=='over':
            games+=1; w=s['score'].index(max(s['score'])) if s['match'] else None
            print('two-player game',s['game'],'score',s['score'],'earned',s['earned'],'coins',s['coins'])
            pg.wait_for_timeout(1200); shot(f'two_over{games}')
            if s['match']:
                keys('O'); q=pk(); assert q['state'] in('aim',) and q['gear']==[{'w':0,'p':0,'a':0,'c':0}]*2 and q['coins']==[0,0] and q['score']==[0,0], 'new match must start even'
                break
            keys('O'); q=pk(); first=q['shopper']; assert q['state']=='shop' and s['earned'][first]>=s['earned'][1-first], 'winner should shop first'
            for it in range(5): keys('O')
            if q['shopper']==first: pass
            shot(f'two_shop{games}_a'); q=pk(); assert q['shopper']==first
            while pk()['menu']>=0 and pk()['state']=='shop' and pk()['shopper']==first: keys('U','O') if True else None; break
            q=pk(); assert q['state']=='shop' and q['shopper']==1-first, q
            keys('D','O','D','O'); shot(f'two_shop{games}_b'); keys('U','U','U','O'); q=pk()
            if q['state']=='shop': keys('U'); keys('O'); q=pk()
            print('  bought:',q['gear'],q['kits'],'coins left',q['coins'])
            assert q['state']=='aim'
        pg.evaluate("for(let i=0;i<6;i++)TV._t.tick(1/60)")
    real=pk()['real']['coins']; print('single-player coins after two-player:',real); assert real==real0
    keys('B','D','D','O')
    while pk()['menu']!=0: keys('U')
    keys('O'); assert pk()['mode']=='cpu'
    g=pk()['gear']; pg.reload(); pg.wait_for_timeout(700); assert pk()['gear']==g; print('saved ok; errors',errs); b.close()
