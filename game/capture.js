// Films the racing game frame by frame: node capture.js <work folder> <shot> [--proof]
// The work folder holds v1.html, t14.html, t23.html and t25.html: the game's versions with its test hook.
const {chromium} = require('playwright');
const fs = require('fs'), path = require('path');
const [, , folder, only, proof] = process.argv, work = path.resolve(folder);
const args = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'];
const tools = process.env.GAME_TOOLS;                 // the game's own source/tools

// Camera beside the player's car: metres ahead, to the right and up; `q` runs from 0 to 1 over the shot.
const own = (from, to, view, extra = '') => `(()=>{renderView(vt);const C=window.own||(window.own=new THREE.PerspectiveCamera(50,1080/1920,.1,6000));
 const f=([u,v,h])=>new THREE.Vector3(me.x+Math.cos(me.a)*u-Math.sin(me.a)*v,rig.position.y+h,me.y+Math.sin(me.a)*u+Math.cos(me.a)*v);
 C.fov=${view};C.updateProjectionMatrix();C.position.copy(f(${from}));C.lookAt(f(${to}));C.layers.mask=cam.layers.mask;C.updateMatrixWorld();${extra};
 (typeof toScreen==='function')?toScreen(sc,C):R.render(sc,C);return R.domElement.toDataURL('image/jpeg',.96)})()`;
const chase = `(()=>{renderView(vt);return R.domElement.toDataURL('image/jpeg',.96)})()`;
const go = s => `launch();goAt=0;step(SIM_DT,false,SIM_DT);for(let i=0;i<${Math.round(s*60)};i++){if(state==='race')apTick();step(SIM_DT,false,SIM_DT)};1`;
const block = `(()=>{const T=THREE,b=new T.Group(),m=(w,h,d,x,y,z,col)=>{const o=new T.Mesh(new T.BoxGeometry(w,h,d),new T.MeshLambertMaterial({color:col}));
 o.position.set(x,y,z);o.castShadow=true;b.add(o)},c=0x0a1cff;m(1.2,.5,4.2,0,.5,0,c);m(.5,.3,1.8,0,.4,2.8,c);m(2,.08,.6,0,.2,3.7,c);m(1.6,.7,.1,0,1.1,-2.2,c);
 for(const x of[-1,1])for(const z of[-1.6,1.7])m(.5,.7,.8,x,.35,z,0x050505);sc.add(b);b.position.set(me.x,rig.position.y,me.y);b.rotation.y=Math.PI/2-me.a;return 1})()`;
const gone = 'cp.visible=false;rig.visible=false';     // the block stands where the player's car was

// v1 is driven by its own little functions.
const first = {
  0: [1.95, `const a=-.85+q*.5,r=7.3-q*1.1,x=me.x+fx*.8,z=me.z+fz*.8;$('hud').style.display='none';fr([x+Math.sin(me.h+a)*r,me.y+2.3-q*.4,z+Math.cos(me.h+a)*r],[x,me.y+.1,z])`, 3],
  1: [1.05, `$('hud').style.display='';hud();fr([me.x-fx*.1,me.y+1.25,me.z-fz*.1],[me.x+fx*30,P[(me.i+6)%M].y+1.3,me.z+fz*30])`, 3],
  // From above, and on the last word (EGG of the way through) it becomes what it looks like.
  2: [3.55, `$('hud').style.display='none';sc.fog=null;cam.near=20;cam.far=9000;cam.up.set(Math.sin(q*.5),0,-Math.cos(q*.5));cam.updateProjectionMatrix();
    if(!window.egg){rib(24,2,[.13,.13,.15]);const T=THREE,s=new T.Shape(P.map(p=>new T.Vector2(p.x,-p.z))),g=new T.Mesh(new T.ShapeGeometry(s),new T.MeshBasicMaterial({color:0xfffdf4,transparent:true}));
     g.rotation.x=-Math.PI/2;g.position.y=40;const y=new T.Mesh(new T.SphereGeometry(250,64,32),new T.MeshLambertMaterial({color:0xff9a00,emissive:0x3a1800})),l=new T.Mesh(new T.SphereGeometry(42,32,16),new T.MeshBasicMaterial({color:0xffffff}));
     l.scale.y=.3;l.position.set(-95,150,-95);window.egg=[g,y,l];sc.add(g,y,l)}
    {const k=Math.max(0,Math.min(1,(q*3.55-EGG)/.22)),b=k<=0?0:1+.35*Math.sin(k*Math.PI)*(1-k*.4)-.0;egg[0].visible=egg[1].visible=egg[2].visible=k>0;egg[0].material.opacity=k;egg[1].position.set(40,45,20);egg[1].scale.set(b||.01,.45*(b||.01),b||.01)}
    fr([0,2500-q*q*(3-2*q)*550,0],[0,0,0])`.replace('EGG', process.env.EGG || 2.3), 3],
};
const Q = {gfx: 'hi', cam: 'chase', assist: 'off', track: 'spielberg', level: 60, laps: 5};
const shots = {
  3: {file: 't14', cfg: Q, dur: 1.5, setup: go(13), pic: chase},
  4: {file: 't14', cfg: Q, dur: 2.5, setup: 'renderShowroom(vt);1', still: true,
    pic: `(()=>{renderShowroom(vt);const C=window.own||(window.own=new THREE.PerspectiveCamera(40,1080/1920,.05,400)),e=q*q*(3-2*q),m=(a,b)=>a+(b-a)*e;
      showCar.rotation.y=0;C.layers.mask=showCam.layers.mask;C.position.set(m(-7.6,-3.1),m(2.5,.75),m(-7.2,-3.1));C.lookAt(m(0,-.85),m(.45,.36),m(0,-1.75));C.updateMatrixWorld();R.render(showroomScene,C);return R.domElement.toDataURL('image/jpeg',.96)})()`},
  5: {file: 't23', cfg: {...Q, weather: 'dry'}, seed: 6, dur: 3.25, drive: '', pic: chase, setup: 'PIT'},
  6: {file: 't25', cfg: {...Q, intro: 'on'}, dur: 2.2, drive: '', setup: 'launch();step(SIM_DT,true,SIM_DT);renderView(vt);intro.t=3.1;1', pic: chase},      // the game's own TV opening
  7: {file: 't25', cfg: Q, dur: 1.9, setup: 'launch();goAt=4.35;for(let i=0;i<60*3.95;i++)step(SIM_DT,false,SIM_DT);1', pic: chase},
  8: {file: 't25', cfg: Q, dur: 1.5, setup: go(8.3), pic: chase},
  9: {file: 't25', cfg: {...Q, cam: 'cockpit', level: 75}, dur: 1.5, setup: go(11.2), pic: chase},
  10: {file: 't25', cfg: {...Q, weather: 'rain'}, dur: 1.4, setup: go(8.6), pic: chase},
  11: {file: 't25', cfg: {...Q, weather: 'night', level: 75}, dur: 1.3, setup: go(11), pic: chase},
  12: {file: 't25', cfg: {...Q, track: 'spa', level: 75}, dur: 1.55, setup: go(19.4), pic: chase},
  13: {file: 't25', cfg: {...Q, cam: 'cockpit'}, dur: 1.55, setup: 'launch();goAt=99;step(SIM_DT,true,SIM_DT);1', extra: block, drive: '', pic: own('[8.4-q*.8,-4.2+q*1.2,1.7]', '[-.6,.3,.75]', 52, gone)},
  14: {file: 't25', cfg: {...Q, cam: 'cockpit'}, dur: 2.75, setup: 'launch();goAt=4.35;step(SIM_DT,true,SIM_DT);for(let i=0;i<60*4.2;i++)step(SIM_DT,false,SIM_DT);1', extra: block,
    drive: '', pic: own('[-9.4+q*.6,-2.6,3.1]', '[7,1.1,.7]', 52, gone)},
};
const save = (shot, i, data) => fs.writeFileSync(`${work}/shots/${shot}-${String(i).padStart(3, '0')}.jpg`, data);
const jpeg = d => Buffer.from(d.split(',')[1], 'base64');

(async () => {
  fs.mkdirSync(work+'/shots', {recursive: true});
  const shot = +only, {file = 'v1', cfg = {}, seed = 1, dur} = shots[shot] || {dur: first[shot][0]};
  const count = Math.ceil(dur*30), wanted = i => !proof || i === 1 || i === count-2;
  const browser = await chromium.launch({args});
  const context = await browser.newContext({viewport: {width: 540, height: 960}, deviceScaleFactor: 2});
  await context.addInitScript(({cfg, seed}) => {
    window.__hold = false; let s = seed>>>0;
    Math.random = () => { s = (s+0x6D2B79F5)|0; let t = Math.imul(s^s>>>15, 1|s); t = t+Math.imul(t^t>>>7, 61|t)^t; return ((t^t>>>14)>>>0)/4294967296 };
    window.__seed = v => { s = v>>>0 };
    for (const k of ['f1cfg', 'f1cfg16']) localStorage.setItem(k, JSON.stringify({v: 19, sound: 'off', music: 'off', intro: 'off', replay: 'off', ...cfg}));
  }, {cfg, seed});
  const page = await context.newPage(); page.setDefaultTimeout(200000);
  page.on('pageerror', e => console.log('ERR', String(e).slice(0, 200)));
  await page.goto(`file://${work}/${file}.html`);
  if (shot in first) {
    const [, look, warm] = first[shot];
    await page.click('#go');
    await page.evaluate(({warm}) => {
      loop = () => {}; S.gp = 9; grid(0); S.m = 'run'; S.t = 5; keys.w = 1; $('tt').textContent = '';
      $('hud').style.cssText = 'inset:200px 20px 190px 12px;position:fixed';
      window.fr = (a, b) => { cam.position.set(...a); cam.lookAt(...b); ren.render(sc, cam) };
      window.go1 = n => { for (let i = 0; i < n; i++) { aiStep(1/30); drive(1/30); const t = at(me.i+4, 2.5); me.h += Math.max(-.02, Math.min(.02, Math.atan2(Math.sin(Math.atan2(t.x-me.x, t.z-me.z)-me.h), Math.cos(Math.atan2(t.x-me.x, t.z-me.z)-me.h)))); S.t += 1/30 } me.g.position.set(me.x, me.y, me.z); me.g.rotation.y = me.h };
      go1(warm*30);
    }, {warm});
    for (let i = 0; i < count; i++) {
      await page.evaluate(({look, q}) => { go1(1); $('tt').textContent = ''; const fx = Math.sin(me.h), fz = Math.cos(me.h); eval(look) }, {look, q: i/(count-1)});
      if (wanted(i)) save(shot, i, await page.screenshot({type: 'jpeg', quality: 96}));
    }
  } else {
    const plan = shots[shot];
    await page.waitForFunction('window.__T', null, {timeout: 90000}); await page.waitForTimeout(2500);
    await page.evaluate(() => { window.__hold = true; window.vt = performance.now(); performance.now = () => window.vt; window.q = 0 });
    const ev = code => page.evaluate(c => window.__T.ev(c), code);
    const auto = fs.readFileSync(tools+'/auto.js', 'utf8').match(/return `([\s\S]*?)`\}\)/)[1];
    await ev(file === 't14' ? auto.replace('safeSpeed(mod(me.idx),', 'safeSpeed(mod(me.idx),wet,') : auto);
    let setup = plan.setup;
    if (setup === 'PIT') {                            // the busy pit lane of the game's own test, stopped as two cars meet
      setup = fs.readFileSync(tools+'/pitlane24.py', 'utf8').split('g.ev("""')[1].split('"""%n')[0].replace(/%%/g, '%').replace('%d', '1')
        .replace('launch();goAt=0', '__seed(6);launch();goAt=0').replace('race%3', '0').replace('3+race%9', '9').replace(/race%2/g, '0')
        .replace('while(t<75)', 'while(t<26.55)').replace("$('go')&&0;reset()", '');
    }
    await ev(setup);
    // A few painted steps wake up the dashboard, the spray and the lights.
    if (!plan.still) await ev(`for(let k=0;k<12;k++){window.vt+=1000/60;${plan.drive ?? "if(state==='race')apTick();"};step(SIM_DT,true,SIM_DT)};renderView(vt);1`);
    if (plan.extra) await ev(plan.extra);
    for (let i = 0; i < count; i++) {
      await ev(`window.vt+=1000/30;window.q=${i/(count-1)};1`);
      if (!plan.still) await ev(`for(let k=0;k<2;k++){${plan.drive ?? "if(state==='race')apTick();"};step(SIM_DT,k===1,SIM_DT)};1`);
      if (wanted(i)) save(shot, i, jpeg(await ev(plan.pic)));
      if (i%15 === 0) console.log(shot, i, count);
    }
  }
  await browser.close();
})().catch(e => { console.log(only, String(e).slice(0, 500)); process.exit(1) });
