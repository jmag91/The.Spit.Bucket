"""Stylesheet and browser scripts for the site. Plain strings; make_site.py assembles the pages."""

FONTS = '<link href="https://fonts.googleapis.com/css2?family=Anton&family=Inter:wght@400;500;600;700&family=Oswald:wght@500;600;700&family=Russo+One&display=swap" rel="stylesheet">'

CSS = r"""
:root{--bg:#141413;--panel:#1d1d1b;--panel2:#242422;--line:#3c3c38;--text:#ecebe6;--mute:#a9a8a0;--red:#ff5a4d;--blue:#6aaeff;
--amber:#f2c75c;--green:#6fdc9a;--redbg:#4a2420;--bluebg:#1f3550;--amberbg:#3d3416;--greenbg:#1d3a2b;--neutralbg:#33332f}
*{box-sizing:border-box}html{scroll-behavior:smooth}
body{margin:0;background:var(--bg);color:var(--text);font:16px/1.5 Inter,system-ui,sans-serif}
a{color:var(--blue)}a:hover{color:#a9d0ff}
.wrap{max-width:1120px;margin:0 auto;padding:12px 16px 56px;display:flex;flex-direction:column;gap:18px}
.disp{font-family:'Oswald','Bebas Neue','Arial Narrow',Impact,sans-serif;text-transform:uppercase;letter-spacing:.02em}
.blk{font-family:'Russo One','Arial Black',Impact,sans-serif;font-weight:400;text-transform:uppercase;letter-spacing:.01em}
.small{font-size:13px;color:var(--mute)}.mute{color:var(--mute)}
h2{font-size:20px;margin:0}h3{font-size:13px;margin:0;color:var(--mute);text-transform:uppercase;letter-spacing:.08em;font-weight:600}
/* top bar */
.topnav{display:flex;flex-wrap:wrap;align-items:center;gap:4px 18px;padding:2px 0}
.topnav a{display:inline-flex;align-items:center;min-height:44px;font-size:14px;font-weight:500;text-decoration:none;color:var(--mute)}
.topnav a:hover,.topnav a.on{color:var(--text)}.topnav .sp{flex:1}
/* panels and sections */
.panel{background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:18px}
.sec{display:flex;flex-direction:column;gap:12px;scroll-margin-top:64px}
.sec>.sech{display:flex;align-items:baseline;gap:10px;border-bottom:1px solid var(--line);padding-bottom:8px}
.sec>.sech h2{font-family:'Oswald',Impact,sans-serif;text-transform:uppercase;letter-spacing:.04em;font-size:22px}
.sec>.sech .small{margin-left:auto;text-align:right}
.two{display:grid;grid-template-columns:1fr 1fr;gap:16px;align-items:start}
@media(max-width:760px){.two,.cols{grid-template-columns:1fr!important}}
.cols{display:grid;grid-template-columns:1fr 1fr;gap:16px;align-items:start}
.side{display:flex;flex-direction:column;gap:14px;min-width:0}
.stack{display:flex;flex-direction:column;gap:12px}
/* tags */
.tag{display:inline-flex;align-items:center;min-height:22px;padding:2px 8px;border-radius:6px;font-size:11px;font-weight:700;letter-spacing:.05em;text-transform:uppercase;background:var(--neutralbg);color:#d8d7d0;white-space:nowrap}
.t-red{background:var(--redbg);color:var(--red)}.t-blue{background:var(--bluebg);color:var(--blue)}.t-amber{background:var(--amberbg);color:var(--amber)}.t-green{background:var(--greenbg);color:var(--green)}
.tags{display:flex;flex-wrap:wrap;gap:6px}
/* rows */
.row{display:flex;justify-content:space-between;gap:12px;padding:7px 0;border-bottom:1px solid var(--line);font-size:14px}
.row:last-child{border:0}.row span:first-child{color:var(--mute)}.row b{font-variant-numeric:tabular-nums;font-weight:600;text-align:right}
.alert{border-radius:10px;padding:12px 14px;font-size:14px;border:1px solid}
.alert.warn{background:var(--amberbg);border-color:#6b5a22;color:var(--amber)}
.alert.ok{background:var(--panel2);border-color:var(--line);color:#d8d7d0}
.form{display:flex;flex-wrap:wrap;gap:6px}.form>div{flex:1 1 120px;min-width:0;background:var(--panel2);border:1px solid var(--line);border-radius:8px;padding:8px;font-size:13px}
.res{display:inline-flex;justify-content:center;width:24px;border-radius:6px;font-weight:800;font-size:12px;padding:2px 0}
.bar{height:8px;border-radius:4px;background:var(--panel2);overflow:hidden;display:flex}
.news a{display:block;padding:8px 0;border-bottom:1px solid var(--line);text-decoration:none;color:var(--text);font-size:14px}
.news a:last-child{border:0}.news a:hover{color:var(--blue)}
/* flags */
.flag{display:grid;grid-template-columns:auto 1fr;gap:4px 12px;align-items:start;padding:10px 0;border-bottom:1px solid var(--line)}
.flag:last-child{border:0}.flag .tag{margin-top:1px}.flag .tx{font-size:14px}.flag .src{grid-column:2;font-size:11px;color:var(--mute)}
.flag a{color:var(--text)}
/* market tiles */
.tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:10px}
.tile{background:var(--panel2);border:1px solid var(--line);border-radius:10px;padding:12px 14px;display:flex;flex-direction:column;gap:2px}
.tile .k{font-size:11px;letter-spacing:.07em;text-transform:uppercase;color:var(--mute);font-weight:600}
.tile .v{font-size:19px;font-weight:700;font-variant-numeric:tabular-nums}.tile .n{font-size:12px;color:var(--mute)}
.r{color:var(--red)}.b{color:var(--blue)}
/* chart */
.chartbox{position:relative;width:100%}svg text{font-family:Inter,system-ui,sans-serif}
.legend{display:flex;flex-wrap:wrap;gap:6px 18px;font-size:13px}
.dot{display:inline-block;width:10px;height:10px;border-radius:50%;margin-right:6px}
/* tables */
table.t{width:100%;border-collapse:collapse;font-size:14px;font-variant-numeric:tabular-nums}
table.t th{font-size:11px;text-transform:uppercase;letter-spacing:.07em;color:var(--mute);text-align:left;padding:6px 8px;border-bottom:1px solid var(--line);font-weight:600}
table.t td{padding:8px;border-bottom:1px solid var(--line)}table.t tr:last-child td{border:0}
table.t .best{color:var(--green);font-weight:700}.tw{overflow-x:auto}
/* head to head */
.h2h{max-width:880px;margin:0 auto;display:grid;grid-template-columns:1fr minmax(110px,150px) 1fr;gap:6px 10px;align-items:center;font-size:14px}
.h2h .lbl{text-align:center;color:var(--mute);font-size:12px;text-transform:uppercase;letter-spacing:.05em}
.h2h .vl,.h2h .vr{display:flex;flex-direction:column;gap:3px;font-variant-numeric:tabular-nums;font-weight:600}
.h2h .vl{align-items:flex-end}.h2h .vr{align-items:flex-start}
.h2h .vl i,.h2h .vr i{display:block;height:5px;border-radius:3px;background:#55554f}
.h2h .win i{background:var(--red)}.h2h .vr.win i{background:var(--blue)}
.h2h .hd{font-size:12px;font-weight:700;text-transform:uppercase;letter-spacing:.06em}
/* inputs / buttons */
label.f{display:flex;flex-direction:column;gap:4px;font-size:12px;color:var(--mute);text-transform:uppercase;letter-spacing:.06em;font-weight:600}
input,select,textarea{font:500 16px Inter,system-ui,sans-serif;color:var(--text);background:#141413;border:1px solid var(--line);border-radius:8px;padding:10px 12px;min-height:44px;width:100%}
input:focus,select:focus,textarea:focus{outline:2px solid var(--blue);outline-offset:1px}
.fgrid{display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));gap:10px}
.btn{font:600 15px Inter,system-ui,sans-serif;color:var(--text);background:var(--panel2);border:1px solid #66665e;border-radius:10px;min-height:44px;padding:0 18px;cursor:pointer;text-decoration:none;display:inline-flex;align-items:center;justify-content:center}
.btn:hover{border-color:var(--text);color:var(--text)}
.btn.red{border-color:var(--red);color:var(--red)}.btn.blue{border-color:var(--blue);color:var(--blue)}
.btn.sel.red{background:var(--redbg)}.btn.sel.blue{background:var(--bluebg)}.btn.sel.pass{background:var(--neutralbg)}
.btnrow{display:flex;flex-wrap:wrap;gap:8px}
.out{background:var(--panel2);border:1px solid var(--line);border-radius:10px;padding:12px 14px;font-size:14px;display:flex;flex-direction:column;gap:4px}
.out b{font-variant-numeric:tabular-nums}
/* sub nav + pager */
.subnav{position:sticky;top:0;z-index:6;background:rgba(20,20,19,.94);backdrop-filter:blur(6px);border-bottom:1px solid var(--line);margin:0 -16px;padding:6px 16px;display:flex;gap:6px;overflow-x:auto;white-space:nowrap}
.subnav a{display:inline-flex;align-items:center;min-height:36px;padding:0 12px;border-radius:18px;font-size:13px;font-weight:600;color:var(--mute);text-decoration:none;border:1px solid transparent}
.subnav a:hover{color:var(--text);border-color:var(--line)}
.pager{display:grid;grid-template-columns:1fr auto 1fr;gap:10px;align-items:center}
.pager a{display:flex;flex-direction:column;gap:2px;min-height:56px;padding:8px 14px;border:1px solid var(--line);border-radius:12px;background:var(--panel);text-decoration:none;color:var(--text)}
.pager a:hover{border-color:var(--text)}.pager .k{font-size:11px;letter-spacing:.08em;text-transform:uppercase;color:var(--mute)}
.pager .nx{text-align:right;align-items:flex-end}.pager .mid{text-align:center;align-items:center;min-width:90px}
.pager .off{visibility:hidden}
@media(prefers-reduced-motion:no-preference){.page{animation:pgin .22s ease-out}@keyframes pgin{from{opacity:0;transform:translateX(12px)}to{opacity:1;transform:none}}}
/* matchup buttons on the contents page: glossy raised bubbles, one glow colour each (--c = r,g,b ; --cl = lighter r,g,b) */
.blk .small,.n .small{font-family:Inter,system-ui,sans-serif;text-transform:none;letter-spacing:0}
.bout{--c:255,59,46;--cl:255,150,140;display:flex;flex-wrap:wrap;align-items:center;gap:10px 18px;text-decoration:none;color:var(--text);position:relative;
padding:20px 24px;border-radius:26px;border:1px solid rgba(var(--cl),.55);
background:radial-gradient(110% 80% at 28% -10%,rgba(255,255,255,.30) 0,rgba(255,255,255,0) 52%),
linear-gradient(180deg,rgba(var(--c),.62) 0,rgba(var(--c),.26) 50%,rgba(var(--c),.10) 100%),#150c0b;
box-shadow:inset 0 2px 2px rgba(255,255,255,.6),inset 0 -14px 22px rgba(0,0,0,.5),inset 0 0 0 1px rgba(255,255,255,.08),
0 9px 0 rgba(var(--c),.38),0 0 20px rgba(var(--c),.6),0 0 54px rgba(var(--c),.3),0 18px 24px rgba(0,0,0,.65);
transition:transform .14s ease,box-shadow .14s ease;animation:neon 3.2s ease-in-out infinite}
.bout::before{content:"";position:absolute;left:5%;right:5%;top:5px;height:30%;border-radius:22px 22px 60% 60%/22px 22px 36% 36%;
background:linear-gradient(180deg,rgba(255,255,255,.26),rgba(255,255,255,0));pointer-events:none}
.bout>*{position:relative}
.bout:hover{transform:translateY(-4px);color:var(--text);box-shadow:inset 0 2px 2px rgba(255,255,255,.7),inset 0 -14px 22px rgba(0,0,0,.45),inset 0 0 0 1px rgba(255,255,255,.12),
0 13px 0 rgba(var(--c),.38),0 0 30px rgba(var(--c),.85),0 0 74px rgba(var(--c),.45),0 24px 28px rgba(0,0,0,.65)}
.bout:active{transform:translateY(8px);box-shadow:inset 0 2px 2px rgba(255,255,255,.5),inset 0 -8px 14px rgba(0,0,0,.5),0 1px 0 rgba(var(--c),.38),0 0 18px rgba(var(--c),.7),0 4px 8px rgba(0,0,0,.6)}
.bout:focus-visible{outline:3px solid #fff;outline-offset:5px}
.bout .go{flex:0 0 100%;text-align:center;font-size:11px;letter-spacing:.2em;text-transform:uppercase;color:rgb(var(--cl));font-weight:700;text-shadow:0 1px 2px rgba(0,0,0,.6)}
.bout .n{flex:1 1 200px;min-width:0;font-size:19px;line-height:1.2;text-shadow:0 2px 3px rgba(0,0,0,.55)}
.bout .mid{flex:0 1 200px;text-align:center;font-size:13px;color:#f3e6e4;text-shadow:0 1px 2px rgba(0,0,0,.7)}
.bout .n .small{color:#f3e6e4;text-shadow:0 1px 2px rgba(0,0,0,.7)}
@keyframes neon{0%,100%{filter:brightness(1)}50%{filter:brightness(1.1)}}
@media(prefers-reduced-motion:reduce){.bout{animation:none;transition:none}.bulb{animation:none!important}}
@media(max-width:600px){.bout .n{flex:1 1 100%!important;text-align:left!important}.bout .mid{flex:1 1 100%;order:3}.bout .n:last-of-type{order:2}.bout .go{order:4}.bout{gap:8px}}
.hdr{display:flex;align-items:center;gap:14px}.avatar{flex:0 0 auto;width:84px;height:84px;border-radius:50%;object-fit:cover;object-position:top;border:3px solid var(--line);background:var(--panel2)}
.avatar.red{border-color:var(--red)}.avatar.blue{border-color:var(--blue)}
/* event header */
.evhead{background:#000;border-radius:16px;border-bottom:3px solid var(--red);padding:28px 16px 24px;text-align:center;display:flex;flex-direction:column;align-items:center;gap:10px}
.evk{font-size:clamp(9px,2.2vw,22px);letter-spacing:.4em;text-transform:uppercase;color:#ff9a90;font-weight:700}
.evname{margin:0;font-size:clamp(22px,5.6vw,56px);line-height:1.1;color:#fff}
.evvenue{font-size:clamp(12px,3.1vw,31px);line-height:1.2;color:#ffd7d2}
.evtime{font-size:clamp(15px,4vw,40px);line-height:1.15;color:#ffd24a;margin-top:6px}
.banner{border:1px solid #6b5a22;background:var(--amberbg);color:var(--amber);border-radius:12px;padding:12px 14px;font-size:14px}
/* cover */
.cover{min-height:100vh;display:flex;align-items:center;justify-content:center;text-align:center;padding:24px;position:relative;overflow:hidden;
background:radial-gradient(ellipse at 50% 38%,#2a1412 0,#141413 62%)}
.cover svg.oct{position:absolute;inset:0;margin:auto;width:min(120vmin,1100px);height:auto;opacity:.16}
.cover .in{position:relative;display:flex;flex-direction:column;align-items:center;gap:28px}
.kick{font-size:13px;letter-spacing:.42em;color:var(--mute);text-transform:uppercase}
.title{font-family:'Anton','Oswald',Impact,'Arial Narrow',sans-serif;text-transform:uppercase;line-height:.92;margin:0;font-weight:400;
font-size:clamp(56px,15vw,168px);letter-spacing:.01em;transform:skewX(-8deg);color:#f6f5f0;text-shadow:0 3px 0 #b1241b,0 6px 0 #6e1510,0 12px 30px rgba(255,60,45,.35)}
.title span{display:block}.title .r{color:var(--red)}
.rule{width:min(520px,70vw);height:4px;background:linear-gradient(90deg,transparent,var(--red),transparent)}
.enter{font-family:'Oswald',Impact,sans-serif;text-transform:uppercase;letter-spacing:.14em;font-size:20px;font-weight:600;color:#fff;
background:#d9241a;border:2px solid #ff6a5e;border-radius:6px;padding:16px 40px;min-height:56px;text-decoration:none;display:inline-flex;align-items:center;
box-shadow:0 0 12px #ff3b2e,0 0 32px rgba(255,59,46,.65),0 0 70px rgba(255,59,46,.35),inset 0 0 14px rgba(255,150,140,.35);animation:glow 2.4s ease-in-out infinite;transition:transform .15s}
.enter:hover{color:#fff;transform:scale(1.04)}.enter:focus-visible{outline:3px solid #fff;outline-offset:4px}
@keyframes glow{0%,100%{box-shadow:0 0 12px #ff3b2e,0 0 32px rgba(255,59,46,.65),0 0 70px rgba(255,59,46,.35),inset 0 0 14px rgba(255,150,140,.35)}
50%{box-shadow:0 0 18px #ff5a4d,0 0 46px rgba(255,59,46,.85),0 0 100px rgba(255,59,46,.5),inset 0 0 18px rgba(255,170,160,.5)}}
@media(prefers-reduced-motion:reduce){.enter{animation:none}}
.fine{font-size:12px;color:var(--mute);max-width:46ch}
/* install + dialog */
.install{display:flex;flex-direction:column;align-items:center;gap:8px;text-align:center;padding:4px 0}
dialog{background:var(--panel);color:var(--text);border:1px solid var(--line);border-radius:12px;max-width:min(440px,92vw);padding:20px}
dialog::backdrop{background:rgba(0,0,0,.65)}
.foot{font-size:12px;color:var(--mute);text-align:center;max-width:70ch;margin:0 auto}
"""

INSTALL_JS = r"""
(function(){
var btn=document.getElementById('install-btn'),box=document.getElementById('install'),dlg=document.getElementById('install-dlg'),msg=document.getElementById('install-msg'),dp=null;
if(window.matchMedia('(display-mode: standalone)').matches||navigator.standalone){box.hidden=true;return}
var ios=/iphone|ipad|ipod/i.test(navigator.userAgent)||(navigator.platform==='MacIntel'&&navigator.maxTouchPoints>1);
window.addEventListener('beforeinstallprompt',function(ev){ev.preventDefault();dp=ev});
window.addEventListener('appinstalled',function(){box.hidden=true});
btn.addEventListener('click',function(){
 if(dp){dp.prompt();dp.userChoice.then(function(){dp=null});return}
 msg.innerHTML=ios?'<ol style="margin:0;padding-left:20px"><li>Open this page in <b>Safari</b>.</li><li>Tap the <b>Share</b> button (square with an arrow).</li><li>Scroll down and tap <b>Add to Home Screen</b>, then <b>Add</b>.</li></ol>'
  :'<ol style="margin:0;padding-left:20px"><li>Open your browser menu (the <b>&#8942;</b> or <b>&#8943;</b> button).</li><li>Tap <b>Install app</b> or <b>Add to Home screen</b>.</li><li>Confirm.</li></ol><p class="small" style="margin:10px 0 0">If you do not see it, open this page in Chrome (Android) or Safari (iPhone).</p>';
 if(dlg.showModal)dlg.showModal();else alert('Use your browser menu: Add to Home screen.')});
if('serviceWorker' in navigator&&location.protocol.indexOf('http')===0){navigator.serviceWorker.register(ROOT+'sw.js').catch(function(){})}
})();
"""

# Shared helpers used by the bout, contents and picks pages.
COMMON_JS = r"""
var SB={
 prob:function(ml){return ml>0?100/(ml+100):-ml/(-ml+100)},
 dec:function(ml){return ml>0?1+ml/100:1+100/-ml},
 fm:function(v){return v==null?'n/a':(v>0?'+'+v:''+v)},
 fair:function(r,b){var pr=SB.prob(r),pb=SB.prob(b),s=pr+pb;return{r:pr/s,b:pb/s,vig:s-1}},
 pct:function(x,d){return (x*100).toFixed(d==null?1:d)+'%'},
 esc:function(s){return String(s).replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})},
 money:function(x){return (x<0?'-$':'$')+Math.abs(x).toFixed(2)},
 amer:function(dec){return dec>=2?'+'+Math.round((dec-1)*100):''+Math.round(-100/(dec-1))},
 get:function(k,d){try{var v=localStorage.getItem(k);return v?JSON.parse(v):d}catch(e){return d}},
 set:function(k,v){try{localStorage.setItem(k,JSON.stringify(v));return true}catch(e){return false}},
 when:function(t,o){return new Date(t).toLocaleString([],o||{month:'short',day:'numeric',hour:'numeric',minute:'2-digit'})}
};
"""

BOUT_JS = r"""
(function(){
var $=function(i){return document.getElementById(i)};
var M=JSON.parse($('meta').textContent),H=JSON.parse($('hist').textContent),BK=JSON.parse($('books').textContent);
var RED='#ff5a4d',BLUE='#6aaeff',GRID='#3c3c38',MUTE='#a9a8a0';
function pts(){return (H.points||[]).map(function(p){return{t:Date.parse(p[0]),r:p[1],b:p[2],s:p[3]}}).filter(function(p){return !isNaN(p.t)})}
function last(){var p=pts();return p.length?p[p.length-1]:null}

/* ---- market tiles: current line, fair chance with the margin removed, move since the first reading */
function market(){
 var P=pts(),l=P.length?P[P.length-1]:null,f=P[0];
 if(!l){$('mk-line').textContent='n/a';$('mk-fair').textContent='n/a';$('mk-vig').textContent='n/a';$('mk-move').textContent='No line recorded yet';return}
 var fr=SB.fair(l.r,l.b),f0=SB.fair(f.r,f.b);
 $('mk-line').innerHTML='<span class="r">'+SB.fm(l.r)+'</span> / <span class="b">'+SB.fm(l.b)+'</span>';
 $('mk-line-n').textContent='as of '+SB.when(l.t)+' · '+l.s;
 $('mk-fair').innerHTML='<span class="r">'+SB.pct(fr.r)+'</span> / <span class="b">'+SB.pct(fr.b)+'</span>';
 $('mk-vig').textContent=SB.pct(fr.vig);$('mk-fair-n').textContent='margin removed from the two prices';$('mk-vig-n').textContent='built into the two prices';
 var d=(fr.r-f0.r)*100;
 if(P.length<2||Math.abs(d)<.05){$('mk-move').textContent='Unchanged';$('mk-move-n').textContent='Opened '+SB.fm(f.r)+' / '+SB.fm(f.b)+' · no change'}
 else{var who=d>0?M.red:M.blue;$('mk-move').innerHTML='<span class="'+(d>0?'r':'b')+'">'+SB.esc(who.split(' ').pop())+'</span> +'+Math.abs(d).toFixed(1)+' pts';
  $('mk-move-n').textContent='win chance · opened '+SB.fm(f.r)+' / '+SB.fm(f.b)+' · '+(P.length-1)+' change'+(P.length===2?'':'s')}
}

/* ---- sharp-move flags: the red side's fair chance moving 3+ points inside 90 minutes */
function sharp(){
 var P=pts(),out=[];
 for(var i=1;i<P.length;i++){var fi=SB.fair(P[i].r,P[i].b).r;
  for(var j=i-1;j>=0&&P[i].t-P[j].t<=90*6e4;j--){var fj=SB.fair(P[j].r,P[j].b).r,d=fi-fj;
   if(Math.abs(d)>=.03){out.push({i:i,j:j,d:d});break}}}
 out.sort(function(a,b){return Math.abs(b.d)-Math.abs(a.d)});out=out.slice(0,3);
 var el=$('sharp');
 if(!out.length){el.innerHTML='<span class="small">No fast moves (3+ points of win chance within 90 minutes) recorded.</span>';return}
 el.innerHTML=out.map(function(o){var a=P[o.j],b=P[o.i],who=o.d>0?M.red:M.blue;
  return '<div class="flag"><span class="tag t-amber">Fast move</span><span class="tx">'+SB.esc(who)+' gained '+(Math.abs(o.d)*100).toFixed(1)+' points of win chance in '+Math.max(1,Math.round((b.t-a.t)/6e4))+' min ('+SB.fm(a.r)+' to '+SB.fm(b.r)+' for '+SB.esc(M.red.split(' ').pop())+', '+SB.when(b.t)+').</span><span class="src">From the recorded line history. A fast move can reflect news or heavy betting, but it can also be a single book adjusting.</span></div>'}).join('');
}

/* ---- books table */
function books(){
 var el=$('bk'),B=(BK&&BK.books)||{},names=Object.keys(B);
 if(!names.length){el.innerHTML='<p class="small" style="margin:0">Only one source is being tracked for this bout. A multi-book table appears when the free Odds API key is added (see README) or when ESPN reports a provider.</p>';return}
 var br=-1,bb=-1,bestR=0,bestB=0;
 names.forEach(function(n,i){var d1=SB.dec(B[n][0]),d2=SB.dec(B[n][1]);if(d1>bestR){bestR=d1;br=i}if(d2>bestB){bestB=d2;bb=i}});
 var rows=names.map(function(n,i){return '<tr><td>'+SB.esc(n)+'</td><td class="'+(i===br?'best':'')+'">'+SB.fm(B[n][0])+(i===br?' &#9733;':'')+'</td><td class="'+(i===bb?'best':'')+'">'+SB.fm(B[n][1])+(i===bb?' &#9733;':'')+'</td></tr>'}).join('');
 el.innerHTML='<div class="tw"><table class="t"><tr><th>Source</th><th class="r">'+SB.esc(M.red.split(' ').pop())+'</th><th class="b">'+SB.esc(M.blue.split(' ').pop())+'</th></tr>'+rows+'</table></div><div class="small" style="margin-top:6px">&#9733; best price for that side. Updated '+SB.when(Date.parse(BK.t||BK.updated||new Date()))+'. Prices come from free feeds and can lag the books.</div>';
}

/* ---- chart */
function chart(){
 var box=$('chart'),P=pts();
 var W=Math.max(320,box.clientWidth),Hh=W<560?300:360,m={l:48,r:16,t:14,b:44},iw=W-m.l-m.r,ih=Hh-m.t-m.b;
 var start=Date.parse(M.start),t0=start-7*864e5,now=Date.now();
 if(!P.length){box.innerHTML='<div class="small" style="padding:28px 0;text-align:center">No line recorded yet. Tracking runs every 5 minutes in the 7 days before the fight, and only if a free line source has this bout.</div>';return}
 if(P[0].t<t0)t0=P[0].t;
 var dom1=Math.min(start,Math.max(now,P[P.length-1].t)+2*36e5);
 var all=[];P.forEach(function(p){all.push(SB.prob(p.r),SB.prob(p.b))});
 var lo=Math.min.apply(null,all),hi=Math.max.apply(null,all),pad=Math.max(.03,(hi-lo)*.2);lo=Math.max(.02,lo-pad);hi=Math.min(.98,hi+pad);
 function X(t){return m.l+(t-t0)/(dom1-t0)*iw}function Y(p){return m.t+(1-(p-lo)/(hi-lo))*ih}
 var s='<svg viewBox="0 0 '+W+' '+Hh+'" width="100%" role="img" aria-label="Line movement chart, '+SB.esc(M.red)+' and '+SB.esc(M.blue)+'">';
 var cand=[-1000,-600,-400,-300,-250,-200,-175,-150,-130,-115,100,115,130,150,175,200,250,300,400,600,1000],shown=0;
 cand.forEach(function(v){var p=SB.prob(v);if(p>lo&&p<hi){shown++;var y=Y(p);s+='<line x1="'+m.l+'" x2="'+(W-m.r)+'" y1="'+y+'" y2="'+y+'" stroke="'+GRID+'"/><text x="'+(m.l-6)+'" y="'+(y+4)+'" text-anchor="end" font-size="11" fill="'+MUTE+'">'+SB.fm(v)+'</text>'}});
 if(shown<2){[lo,hi].forEach(function(p){var v=p>=.5?Math.round(-100*p/(1-p)):Math.round(100*(1-p)/p),y=Y(p);s+='<text x="'+(m.l-6)+'" y="'+(y+4)+'" text-anchor="end" font-size="11" fill="'+MUTE+'">'+SB.fm(v)+'</text>'})}
 var d0=new Date(t0);d0.setHours(24,0,0,0);
 for(var t=d0.getTime();t<=dom1;t+=864e5){var x=X(t);s+='<line x1="'+x+'" x2="'+x+'" y1="'+m.t+'" y2="'+(m.t+ih)+'" stroke="'+GRID+'" stroke-dasharray="2 4"/><text x="'+x+'" y="'+(Hh-22)+'" text-anchor="middle" font-size="11" fill="'+MUTE+'">'+new Date(t).toLocaleDateString([],{weekday:'short',day:'numeric'})+'</text>'}
 s+='<text x="'+(m.l+iw)+'" y="'+(Hh-6)+'" text-anchor="end" font-size="11" fill="'+MUTE+'">Fight starts '+SB.esc(SB.when(start,{weekday:'short',hour:'numeric',minute:'2-digit'}))+'</text>';
 if(now>t0&&now<dom1)s+='<line x1="'+X(now)+'" x2="'+X(now)+'" y1="'+m.t+'" y2="'+(m.t+ih)+'" stroke="'+MUTE+'"/><text x="'+(X(now)-4)+'" y="'+(m.t+11)+'" text-anchor="end" font-size="11" fill="'+MUTE+'">now</text>';
 var tend=Math.min(Math.max(now,P[P.length-1].t),dom1);
 function path(k){var d='M'+X(P[0].t)+' '+Y(SB.prob(P[0][k]));for(var i=1;i<P.length;i++){d+=' H'+X(P[i].t)+' V'+Y(SB.prob(P[i][k]))}return d+' H'+X(tend)}
 s+='<path d="'+path('r')+'" fill="none" stroke="'+RED+'" stroke-width="2.5" stroke-linejoin="round"/><path d="'+path('b')+'" fill="none" stroke="'+BLUE+'" stroke-width="2.5" stroke-linejoin="round"/>';
 P.forEach(function(p,i){['r','b'].forEach(function(k){var c=k==='r'?RED:BLUE,nm=k==='r'?M.red:M.blue;
  var tip=nm+' '+SB.fm(p[k])+' · '+SB.when(p.t)+(i?'':' (first reading)')+' · '+p.s;
  s+='<circle cx="'+X(p.t)+'" cy="'+Y(SB.prob(p[k]))+'" r="4.5" fill="#141413" stroke="'+c+'" stroke-width="2.5"><title>'+SB.esc(tip)+'</title></circle>'})});
 box.innerHTML=s+'</svg>';
}
function stamp(u){$('chk').textContent=u?'Tracker last ran '+SB.when(Date.parse(u)):''}

/* ---- price check: compare a price you are offered with the market, and size a stake */
var dirty=false;
function calc(){
 var side=$('pc-side').value,L=last(),odds=parseInt($('pc-odds').value,10),stake=parseFloat($('pc-stake').value),bank=parseFloat($('pc-bank').value),ch=parseFloat($('pc-ch').value);
 var out=$('pc-out');
 if(!odds||Math.abs(odds)<100){out.innerHTML='<span class="small">Enter American odds such as -150 or +130.</span>';return}
 var imp=SB.prob(odds),d=SB.dec(odds),rows=[];
 rows.push(['Break-even win chance at this price','<b>'+SB.pct(imp)+'</b>']);
 var fairp=null;
 if(L){var f=SB.fair(L.r,L.b);fairp=side==='r'?f.r:f.b;rows.push(['Market win chance (margin removed)','<b>'+SB.pct(fairp)+'</b>']);
  var e=(fairp-imp)*100;rows.push(['Price vs. market',(e>=0?'<b class="best" style="color:var(--green)">':'<b style="color:var(--amber)">')+(e>=0?'+':'')+e.toFixed(1)+' pts</b> <span class="small">'+(e>=0?'better than the market-fair price':'worse than the market-fair price')+'</span>'])}
 if(stake>0){rows.push(['Profit if it wins','<b>'+SB.money(stake*(d-1))+'</b> <span class="small">(total return '+SB.money(stake*d)+')</span>'])}
 var p=isNaN(ch)?fairp:ch/100;
 if(p!=null&&stake>0){var ev=p*stake*(d-1)-(1-p)*stake;rows.push(['Expected value at '+SB.pct(p,0)+' win chance',(ev>=0?'<b style="color:var(--green)">':'<b style="color:var(--amber)">')+SB.money(ev)+'</b>'+(isNaN(ch)?' <span class="small">(using the market chance)</span>':' <span class="small">(your estimate)</span>')])}
 if(p!=null&&bank>0&&!isNaN(ch)){var b2=d-1,k=(b2*p-(1-p))/b2;rows.push(['Quarter-Kelly stake',k>0?'<b>'+SB.money(bank*k*.25)+'</b> <span class="small">('+(k*25).toFixed(1)+'% of bankroll; full Kelly is '+(k*100).toFixed(1)+'%)</span>':'<b>$0.00</b> <span class="small">(no edge at your estimate)</span>'])}
 out.innerHTML=rows.map(function(r){return '<div class="row"><span>'+r[0]+'</span><span>'+r[1]+'</span></div>'}).join('')+'<div class="small" style="margin-top:6px">A tool for arithmetic, not a prediction. Your win-chance estimate is the part that matters, and it is the hardest to get right.</div>';
}
function prefill(){if(dirty)return;var L=last();if(!L)return;$('pc-odds').value=$('pc-side').value==='r'?L.r:L.b}

/* ---- my pick */
var KEY='sb_picks',sel=null;
function pickUI(){
 var P=SB.get(KEY,{}),mine=P[M.id];
 ['red','blue','pass'].forEach(function(k){$('pk-'+k).classList.toggle('sel',!!(mine&&mine.side===k))});
 $('pk-saved').innerHTML=mine?'Saved: <b>'+(mine.side==='pass'?'Pass':SB.esc(mine.name))+'</b>'+(mine.side!=='pass'?' at '+SB.fm(mine.odds)+', stake '+SB.money(mine.stake||0):'')+(mine.note?' · '+SB.esc(mine.note):'')+' <a href="#" id="pk-del">Remove</a>':'<span class="small">Nothing saved for this fight. Picks stay on this device only.</span>';
 var d=$('pk-del');if(d)d.onclick=function(e){e.preventDefault();var q=SB.get(KEY,{});delete q[M.id];SB.set(KEY,q);pickUI()};
}
function savePick(side){
 var L=last(),odds=parseInt($('pk-odds').value,10);if(isNaN(odds)&&L)odds=side==='blue'?L.b:L.r;
 var P=SB.get(KEY,{});
 P[M.id]={id:M.id,side:side,name:side==='red'?M.red:side==='blue'?M.blue:'',red:M.red,blue:M.blue,odds:side==='pass'?null:odds,stake:parseFloat($('pk-stake').value)||0,note:$('pk-note').value.slice(0,200),event:M.event,date:M.date,ts:Date.now(),result:(P[M.id]&&P[M.id].result)||''};
 if(!SB.set(KEY,P))alert('Could not save: your browser is blocking local storage.');
 pickUI();
}

/* ---- live data, pager */
function all(){market();sharp();books();chart()}
function pull(){
 if(!M.live)return;
 fetch(M.live+'history.json?t='+Date.now(),{cache:'no-store'}).then(function(r){if(!r.ok)throw 0;return r.json()}).then(function(j){var b=j.bouts&&j.bouts[M.id];if(b)H=b;stamp(j.updated);all();prefill();calc()}).catch(function(){});
 fetch(M.live+'books.json?t='+Date.now(),{cache:'no-store'}).then(function(r){if(!r.ok)throw 0;return r.json()}).then(function(j){var b=j.bouts&&j.bouts[M.id];if(b){BK=b;books()}}).catch(function(){});
}
['pc-side','pc-odds','pc-ch','pc-stake','pc-bank'].forEach(function(i){$(i).addEventListener('input',function(e){if(i==='pc-odds')dirty=true;if(i==='pc-side'){dirty=false;prefill()}calc()})});
$('pk-red').onclick=function(){savePick('red')};$('pk-blue').onclick=function(){savePick('blue')};$('pk-pass').onclick=function(){savePick('pass')};
all();stamp(M.updated);prefill();calc();pickUI();pull();setInterval(pull,300000);window.addEventListener('resize',chart);

var pv=$('prev-link'),nx=$('next-link');
document.addEventListener('keydown',function(e){var t=document.activeElement&&document.activeElement.tagName;if(/INPUT|TEXTAREA|SELECT/.test(t)||e.metaKey||e.ctrlKey||e.altKey)return;
 if(e.key==='ArrowLeft'&&pv&&pv.href)location.href=pv.href;if(e.key==='ArrowRight'&&nx&&nx.href)location.href=nx.href});
var sx=null,sy=null;
document.addEventListener('touchstart',function(e){var t=e.target;if(t.closest&&t.closest('input,select,textarea,.tw,#chart')){sx=null;return}sx=e.touches[0].clientX;sy=e.touches[0].clientY},{passive:true});
document.addEventListener('touchend',function(e){if(sx==null)return;var dx=e.changedTouches[0].clientX-sx,dy=e.changedTouches[0].clientY-sy;sx=null;
 if(Math.abs(dx)>90&&Math.abs(dy)<50){if(dx<0&&nx&&nx.href)location.href=nx.href;if(dx>0&&pv&&pv.href)location.href=pv.href}},{passive:true});
})();
"""

CONTENTS_JS = r"""
(function(){
var C=JSON.parse(document.getElementById('cdata').textContent),live=C.live,H=C.hist||{};
function cur(b){var p=(H[b.id]||{}).points||[];return p.length?p[p.length-1]:null}
function paint(){
 C.bouts.forEach(function(b){var l=cur(b),el=document.getElementById('ln-'+b.id),ch=document.getElementById('ch-'+b.id);
  if(el)el.textContent=l?SB.fm(l[1])+' / '+SB.fm(l[2]):'Line not tracked yet';
  if(ch){var n=((H[b.id]||{}).points||[]).length;ch.textContent=Math.max(n-1,0)+' line change'+(n===2?'':'s')}})
}
function since(){
 var seen=SB.get('sb_seen',{}),moved=[];
 C.bouts.forEach(function(b){var l=cur(b);if(!l)return;var s=seen[b.id];
  if(s&&(s[0]!==l[1]||s[1]!==l[2]))moved.push({b:b,from:s,to:[l[1],l[2]],at:s[2]});
  seen[b.id]=[l[1],l[2],Date.now()]});
 SB.set('sb_seen',seen);
 var el=document.getElementById('since');
 if(moved.length){el.hidden=false;el.innerHTML='<b>Since your last visit, '+moved.length+' line'+(moved.length>1?'s have':' has')+' moved:</b><br>'+moved.map(function(m){
  return '<a href="bout/'+m.b.id+'.html" style="color:inherit">'+SB.esc(m.b.red)+' vs '+SB.esc(m.b.blue)+'</a>: '+SB.fm(m.from[0])+' / '+SB.fm(m.from[1])+' &rarr; '+SB.fm(m.to[0])+' / '+SB.fm(m.to[1])}).join('<br>')}
}
function go(){paint();since()}
if(live){fetch(live+'history.json?t='+Date.now(),{cache:'no-store'}).then(function(r){if(!r.ok)throw 0;return r.json()}).then(function(j){if(j.bouts)H=j.bouts;go()}).catch(go)}else go();
})();
"""

PICKS_JS = r"""
(function(){
var KEY='sb_picks',$=function(i){return document.getElementById(i)};
function load(){return SB.get(KEY,{})}
function list(){var P=load();return Object.keys(P).map(function(k){return P[k]}).sort(function(a,b){return b.ts-a.ts})}
function profit(p){if(!p.odds||!p.stake)return 0;return p.result==='W'?p.stake*(SB.dec(p.odds)-1):p.result==='L'?-p.stake:0}
function render(){
 var L=list(),bets=L.filter(function(p){return p.side!=='pass'}),done=bets.filter(function(p){return p.result==='W'||p.result==='L'});
 var w=done.filter(function(p){return p.result==='W'}).length,staked=done.reduce(function(a,p){return a+(p.stake||0)},0),pr=done.reduce(function(a,p){return a+profit(p)},0);
 $('sum').innerHTML=bets.length?'<div class="tiles"><div class="tile"><span class="k">Picks</span><span class="v">'+bets.length+'</span><span class="n">'+(bets.length-done.length)+' pending</span></div><div class="tile"><span class="k">Record</span><span class="v">'+w+'-'+(done.length-w)+'</span><span class="n">settled picks</span></div><div class="tile"><span class="k">Profit</span><span class="v" style="color:'+(pr>=0?'var(--green)':'var(--amber)')+'">'+SB.money(pr)+'</span><span class="n">on settled picks</span></div><div class="tile"><span class="k">Return on stake</span><span class="v">'+(staked?(pr/staked*100).toFixed(1)+'%':'n/a')+'</span><span class="n">'+SB.money(staked)+' staked</span></div></div>':'';
 if(!L.length){$('rows').innerHTML='<p class="small">No picks yet. Open a fight and use the My pick section at the bottom.</p>';$('parlay').hidden=true;return}
 $('rows').innerHTML='<div class="tw"><table class="t"><tr><th>Fight</th><th>Pick</th><th>Odds</th><th>Stake</th><th>Result</th><th></th></tr>'+L.map(function(p){
  return '<tr><td><a href="bout/'+SB.esc(p.id)+'.html">'+SB.esc(p.red)+' vs '+SB.esc(p.blue)+'</a><div class="small">'+SB.esc(p.event||'')+'</div>'+(p.note?'<div class="small">'+SB.esc(p.note)+'</div>':'')+'</td><td>'+(p.side==='pass'?'Pass':SB.esc(p.name))+'</td><td>'+(p.odds?SB.fm(p.odds):'')+'</td><td>'+(p.stake?SB.money(p.stake):'')+'</td><td>'+
  (p.side==='pass'?'':'<select data-id="'+SB.esc(p.id)+'" class="res-sel" style="min-height:36px;padding:4px 8px"><option value="">Pending</option><option value="W"'+(p.result==='W'?' selected':'')+'>Won</option><option value="L"'+(p.result==='L'?' selected':'')+'>Lost</option><option value="P"'+(p.result==='P'?' selected':'')+'>Push</option></select>')+'</td><td><a href="#" data-del="'+SB.esc(p.id)+'">Remove</a></td></tr>'}).join('')+'</table></div>';
 Array.prototype.forEach.call(document.querySelectorAll('.res-sel'),function(s){s.onchange=function(){var P=load();P[s.getAttribute('data-id')].result=s.value;SB.set(KEY,P);render()}});
 Array.prototype.forEach.call(document.querySelectorAll('[data-del]'),function(a){a.onclick=function(e){e.preventDefault();var P=load();delete P[a.getAttribute('data-del')];SB.set(KEY,P);render()}});
 parlay(bets.filter(function(p){return !p.result}));
}
function parlay(pend){
 var el=$('parlay');
 if(pend.length<2){el.hidden=false;$('pl-body').innerHTML='<p class="small" style="margin:0">Save two or more pending picks to build a parlay.</p>';return}
 el.hidden=false;
 $('pl-body').innerHTML='<div class="stack">'+pend.map(function(p){return '<label style="display:flex;gap:10px;align-items:center;font-size:14px"><input type="checkbox" class="pl-ck" value="'+SB.esc(p.id)+'" style="width:20px;min-height:20px"> '+SB.esc(p.name)+' <span class="mute">('+SB.fm(p.odds)+')</span></label>'}).join('')+'</div>'+
  '<div class="fgrid" style="margin-top:12px"><label class="f">Parlay stake ($)<input id="pl-stake" type="number" min="0" step="1" value="10"></label></div><div class="out" id="pl-out" style="margin-top:12px"><span class="small">Tick the legs you want to combine.</span></div>';
 function upd(){
  var ids=Array.prototype.filter.call(document.querySelectorAll('.pl-ck'),function(c){return c.checked}).map(function(c){return c.value}),P=load(),stake=parseFloat($('pl-stake').value)||0;
  if(ids.length<2){$('pl-out').innerHTML='<span class="small">Tick at least two legs.</span>';return}
  var dec=1,imp=1;ids.forEach(function(i){dec*=SB.dec(P[i].odds);imp*=SB.prob(P[i].odds)});
  $('pl-out').innerHTML='<div class="row"><span>Combined odds</span><b>'+SB.amer(dec)+'</b></div><div class="row"><span>Break-even chance (all '+ids.length+' must win)</span><b>'+SB.pct(imp)+'</b></div><div class="row"><span>Profit if all win</span><b>'+SB.money(stake*(dec-1))+'</b></div><div class="small" style="margin-top:6px">Assumes the legs are independent and uses the odds you saved. If one leg loses, the whole parlay loses.</div>';
 }
 Array.prototype.forEach.call(document.querySelectorAll('.pl-ck'),function(c){c.onchange=upd});$('pl-stake').oninput=upd;
}
render();
})();
"""
