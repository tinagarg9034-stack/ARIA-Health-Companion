ARIA.renderShell('dashboard');
const u=JSON.parse(localStorage.getItem('aria_user')||'{}');
document.getElementById('userFirst').textContent=(u.name|| u.full_name||'User').split(' ')[0];
document.getElementById('datePill').textContent=ARIA.todayPill();

// Top HR ticker mirror
let hr=72;setInterval(()=>{hr+=Math.round((Math.random()-.5)*4);hr=Math.max(64,Math.min(82,hr));document.getElementById('hrTop').textContent=hr;},2500);

// Sparklines
document.querySelectorAll('canvas.sp').forEach(c=>{
  const data=c.dataset.d.split(',').map(Number);
  ARIA.spark(c,data,c.dataset.color);
});

// EKG
ARIA.drawEKG(document.getElementById('ekg'));

// Body systems — restrained palette: only semantic colors
const systems=[
  {name:'Cardiovascular',pct:78,risk:'Low',color:'#22c55e',ins:'Resting HR within optimal range'},
  {name:'Respiratory',pct:62,risk:'Moderate',color:'#f59e0b',ins:'High AQI today — limit outdoor activity'},
  {name:'Neurological',pct:84,risk:'Low',color:'#22c55e',ins:'Stress markers improving this week'},
  {name:'Hydration',pct:52,risk:'Moderate',color:'#f59e0b',ins:'Below daily target — drink 4 more glasses'},
  {name:'Musculoskeletal',pct:88,risk:'Low',color:'#22c55e',ins:'Activity levels strong — keep going'},
  {name:'Sleep',pct:68,risk:'Moderate',color:'#f59e0b',ins:'Sleep duration trending below 7h'},
];
const sysHost=document.getElementById('systems');
systems.forEach(s=>{
  const C=2*Math.PI*28;
  const off=C-(s.pct/100)*C;
  sysHost.insertAdjacentHTML('beforeend',`
    <div class="card sys-card fade-in">
      <div class="ring">
        <svg viewBox="0 0 64 64">
          <circle cx="32" cy="32" r="28" fill="none" stroke="rgba(255,255,255,.06)" stroke-width="4"/>
          <circle cx="32" cy="32" r="28" fill="none" stroke="${s.color}" stroke-width="4" stroke-linecap="round"
            stroke-dasharray="${C}" stroke-dashoffset="${C}" style="animation:ring 1.4s ease forwards;animation-delay:.1s"/>
          <style>@keyframes ring{to{stroke-dashoffset:${off}}}</style>
        </svg>
        <div class="label mono">${s.pct}</div>
      </div>
      <div style="flex:1">
        <div class="row between"><h4>${s.name}</h4><span class="badge ${s.risk==='Low'?'green':s.risk==='Moderate'?'amber':'red'}">${s.risk}</span></div>
        <div class="ins">${s.ins}</div>
      </div>
    </div>`);
});

// Heatmap (7 rows x 15 cols not needed; using 30 cells in 15-col grid = 2 rows; keep richer 5x15)
const hm=document.getElementById('heatmap');
const today=new Date();
for(let i=29;i>=0;i--){
  const v=Math.random();
  const op=v<.2?.1:v<.5?.3:v<.8?.6:1;
  const d=new Date(today);d.setDate(today.getDate()-i);
  const lbl=d.toLocaleDateString('en-US',{month:'short',day:'numeric'});
  const lvl=v<.2?'Quiet':v<.5?'Light':v<.8?'Active':'Very Active';
  hm.insertAdjacentHTML('beforeend',`<div class="cell" style="background:rgba(14,165,233,${op*.55})"><span class="tip">${lbl} · ${lvl}</span></div>`);
}

// Logs — neutral palette
const logs=[
  {type:'Symptom',desc:'Mild headache (2/5)',time:'2h ago'},
  {type:'Hydration',desc:'500ml water logged',time:'4h ago'},
  {type:'Mood',desc:'Feeling focused, calm',time:'6h ago'},
  {type:'Activity',desc:'30 min walk · 3.2 km',time:'Yesterday'},
];
const lh=document.getElementById('logs');
logs.forEach(l=>lh.insertAdjacentHTML('beforeend',`
  <div class="log-item">
    <div class="dot"></div>
    <div class="lbody"><div class="ltype">${l.type}</div><div class="ldesc">${l.desc}</div></div>
    <div class="ltime">${l.time}</div>
  </div>`));

// Nudges
const nudges=[
  {cls:'teal',b:'Drink a glass of water',why:"You're 48% below daily target"},
  {cls:'',b:'Wear a mask outside',why:'AQI in your area is 142 (Unhealthy)'},
  {cls:'',b:'Wind down by 11 PM',why:'Sleep dropped to 6.2h average this week'},
];
const nh=document.getElementById('nudges');
nudges.forEach(n=>nh.insertAdjacentHTML('beforeend',`
  <div class="nudge-card ${n.cls}">
    <div style="flex:1"><div class="b">${n.b}</div><div class="why">${n.why}</div></div>
    <button class="x" onclick="this.parentElement.style.display='none';ARIA.toast('Nudge dismissed')">×</button>
  </div>`));

// Trend bar chart
(function(){
  const c=document.getElementById('trend');
  const ctx=c.getContext('2d');const dpr=devicePixelRatio||1;
  function size(){const r=c.getBoundingClientRect();c.width=r.width*dpr;c.height=r.height*dpr;ctx.scale(dpr,dpr);}
  size();
  const W=c.getBoundingClientRect().width,H=c.getBoundingClientRect().height;
  const labels=['Mon','Tue','Wed','Thu','Fri','Sat','Sun'];
  const sym=[2,3,1,4,2,1,3]; const mood=[7,6,8,5,7,8,8];
  const max=10;
  const padL=36,padB=28,padT=14,padR=10;
  const cw=W-padL-padR,ch=H-padT-padB;
  // grid
  ctx.strokeStyle='rgba(255,255,255,.06)';ctx.lineWidth=1;
  for(let i=0;i<=5;i++){const y=padT+ch*(i/5);ctx.beginPath();ctx.moveTo(padL,y);ctx.lineTo(W-padR,y);ctx.stroke();
    ctx.fillStyle='rgba(125,184,212,.6)';ctx.font='10px JetBrains Mono';ctx.fillText(String(max-i*2),4,y+3);}
  const bw=cw/labels.length;
  let prog=0;
  function frame(){
    prog=Math.min(1,prog+.04);
    ctx.clearRect(0,0,W,H);
    ctx.strokeStyle='rgba(255,255,255,.06)';
    for(let i=0;i<=5;i++){const y=padT+ch*(i/5);ctx.beginPath();ctx.moveTo(padL,y);ctx.lineTo(W-padR,y);ctx.stroke();
      ctx.fillStyle='rgba(125,184,212,.6)';ctx.font='10px JetBrains Mono';ctx.fillText(String(max-i*2),4,y+3);}
    labels.forEach((lb,i)=>{
      const x=padL+i*bw+8;
      const bw2=(bw-16)/2-3;
      const sH=(sym[i]/max)*ch*prog;
      const mH=(mood[i]/max)*ch*prog;
      ctx.fillStyle='rgba(14,165,233,.85)';ctx.fillRect(x,padT+ch-sH,bw2,sH);
      ctx.fillStyle='rgba(148,163,184,.6)';ctx.fillRect(x+bw2+6,padT+ch-mH,bw2,mH);
      ctx.fillStyle='rgba(148,163,184,.7)';ctx.font='11px Inter';ctx.fillText(lb,x+bw/2-16,H-8);
    });
    if(prog<1) requestAnimationFrame(frame);
  }
  frame();
})();
