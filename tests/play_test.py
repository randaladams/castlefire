from playwright.sync_api import sync_playwright
import json, os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE=ROOT+'/index.html'
os.makedirs(ROOT+'/shots',exist_ok=True)
os.chdir(ROOT)
# Plays full matches with simulated remote presses. Needs: pip install playwright
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':1280,'height':720})
    errs=[]; pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('console',lambda m:errs.append(m.text) if m.type=='error' else None)
    pg.goto('file://'+PAGE+''); pg.wait_for_timeout(900)
    pk=lambda:pg.evaluate('TV.peek()'); shot=lambda n:pg.screenshot(path=f'shots/{n}.png')
    shot('1title'); pg.keyboard.press('Enter'); pg.wait_for_timeout(500); shot('2aim')
    h=pk(); pg.keyboard.press('ArrowUp'); pg.keyboard.press('ArrowRight'); h2=pk(); print('press',h['ang'],h2['ang'],h['pow'],h2['pow'])
    pg.keyboard.down('ArrowUp'); pg.wait_for_timeout(900); pg.keyboard.up('ArrowUp'); print('held',pk()['ang'])
    pg.keyboard.press('Escape'); pg.wait_for_timeout(200); shot('3pause'); pg.keyboard.press('Escape'); print('resumed',pk()['state'])
    # AI + fairness statistics
    print(json.dumps(pg.evaluate('''()=>{const T=TV._t,out={};
      let solv=0,n=0;for(let i=0;i<60;i++){T.newGame();const s=T.sides();
        for(const w of [-10,10])for(const d of [0,1]){T.set({wind:w});let ok=0;for(let a=40;a<=80&&!ok;a+=2)for(let q=40;q<=100&&!ok;q++){const o=T.launch(s[d],a,q);let r;while(!r){T.step(o,1/60);r=T.check(o)}if(r.type=='castle'&&r.s===s[1-d])ok=1;}n++;solv+=ok;}}
      out.solvable=solv+'/'+n;
      for(const d of [0,1,2]){out['d'+d]=[0,1,2,4,7].map(rd=>{let h=0;for(let i=0;i<80;i++){T.newGame();T.newWind();T.set({diff:d,round:rd});const m=T.plan(),o=T.launch(T.sides()[1],m.a,m.p);let r;while(!r){T.step(o,1/120);r=T.check(o)}if(r.type=='castle'&&r.s===T.sides()[0])h++}return Math.round(h/80*100)+'%'})}
      let t0=performance.now();T.plan();out.planMs=performance.now()-t0;T.set({diff:1});return out}''')))
    # play whole matches with remote keys, solving for a shot, then use real key presses
    for game in range(3):
        pg.evaluate("TV._t.newGame()")
        pg.keyboard.press('Escape');pg.wait_for_timeout(50)
        while pk()['state']!='title':
            pg.keyboard.press('ArrowDown') if pk()['state']=='pause' else None
            pg.keyboard.press('Enter' if pk()['state']=='pause' else 'Escape'); pg.wait_for_timeout(60)
        pg.keyboard.press('Enter'); k=0; snapped=set()
        while pk()['state']!='over' and k<3000:
            k+=1; s=pk()
            if s['state']=='aim':
                off=[9,4,0][min(2,s['shots']//2)] if game else 0
                if game==2: off=15
                a=pg.evaluate('''(off)=>{const T=TV._t,s=T.sides();let b=null;for(let a=45;a<=75;a+=3)for(let q=40;q<=100;q++){const o=T.launch(s[0],a,q);let r;while(!r){T.step(o,1/120);r=T.check(o)}if(r.type=='castle'&&r.s===s[1]){const d=Math.abs(o.x-s[1].x);if(!b||d<b.d)b={a,q,d}}}return {a:b.a,q:Math.min(100,b.q+off)}}''',off)
                while pk()['ang']!=a['a']: pg.keyboard.press('ArrowUp' if pk()['ang']<a['a'] else 'ArrowDown')
                while pk()['pow']!=a['q']: pg.keyboard.press('ArrowRight' if pk()['pow']<a['q'] else 'ArrowLeft')
                pg.keyboard.press('Enter')
            pg.evaluate("for(let i=0;i<6;i++)TV._t.tick(1/60)")
            s=pk()
            if game<2 and s['state'] in('fly','after','cpu') and s['shots']>=3 and (s['state'],s['turn']) not in snapped and k%3==0:
                snapped.add((s['state'],s['turn'])); pg.wait_for_timeout(40); shot(f"g{game}_{s['state']}_{s['turn']}")
        s=pk(); print('game',game,s['hp'],'shots',s['shots'],s['wins']); pg.wait_for_timeout(1300); shot(f'g{game}_over')
        pg.keyboard.press('Enter'); print('again',pk()['state'])
    print('errors',errs); b.close()
