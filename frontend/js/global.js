// ARIA global helpers
(function(){
  // Particles removed for clinical aesthetic
  function spawnParticles(){}

  // Auth gate
  window.ARIA = window.ARIA || {};

const storedUser = localStorage.getItem("aria_user");

try {
  ARIA.user = storedUser ? JSON.parse(storedUser) : null;
} catch (error) {
  console.error("Invalid user data in localStorage");
  localStorage.removeItem("aria_user");
  ARIA.user = null;
}
  ARIA.requireAuth = function(){
    if(!ARIA.user){ location.replace('login.html'); }
  };
   ARIA.logout = function(){
  localStorage.removeItem('aria_user');
  localStorage.removeItem('aria_token');
  location.replace('login.html');
};

  // Toast
  ARIA.toast = function(msg, type){
    let host=document.querySelector('.toast-host');
    if(!host){host=document.createElement('div');host.className='toast-host';document.body.appendChild(host);}
    const t=document.createElement('div');t.className='toast'+(type==='error'?' error':'');t.textContent=msg;
    host.appendChild(t);
    setTimeout(()=>{t.style.opacity='0';t.style.transform='translateX(120%)';},2800);
    setTimeout(()=>t.remove(),3200);
  };

  // Sidebar render
  ARIA.renderShell = function(activeKey){
    ARIA.requireAuth();
    const svg=(d,extra)=>`<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">${d}${extra||''}</svg>`;
    const ICONS={
      dashboard:svg('<rect x="3" y="3" width="7" height="9" rx="1.5"/><rect x="14" y="3" width="7" height="5" rx="1.5"/><rect x="14" y="12" width="7" height="9" rx="1.5"/><rect x="3" y="16" width="7" height="5" rx="1.5"/>'),
      chat:svg('<path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>'),
      voice:svg('<rect x="9" y="2" width="6" height="13" rx="3"/><path d="M5 10v2a7 7 0 0 0 14 0v-2M12 19v3"/>'),
      memory:svg('<path d="M12 2a4 4 0 0 0-4 4 4 4 0 0 0-4 4v6a4 4 0 0 0 4 4 4 4 0 0 0 8 0 4 4 0 0 0 4-4v-6a4 4 0 0 0-4-4 4 4 0 0 0-4-4z"/>'),
      insights:svg('<path d="M3 3v18h18"/><path d="M7 14l4-4 4 4 5-6"/>'),
      nudges:svg('<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>'),
      appointments:svg('<rect x="3" y="4" width="18" height="18" rx="2"/><path d="M16 2v4M8 2v4M3 10h18"/>'),
      lab:svg('<path d="M9 2v6L4 19a2 2 0 0 0 2 3h12a2 2 0 0 0 2-3l-5-11V2"/><path d="M8 2h8"/>'),
      emergency:svg('<path d="M12 2L2 22h20z"/><path d="M12 9v4M12 17h.01"/>'),
      settings:svg('<circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 1 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 1 1-4 0v-.09a1.65 1.65 0 0 0-1-1.51 1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 1 1-2.83-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 1 1 0-4h.09a1.65 1.65 0 0 0 1.51-1 1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 1 1 2.83-2.83l.06.06a1.65 1.65 0 0 0 1.82.33h0a1.65 1.65 0 0 0 1-1.51V3a2 2 0 1 1 4 0v.09a1.65 1.65 0 0 0 1 1.51h0a1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 1 1 2.83 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82v0a1.65 1.65 0 0 0 1.51 1H21a2 2 0 1 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z"/>'),
    };
    const nav=[
      {k:'dashboard',label:'Dashboard',href:'dashboard.html'},
      {k:'chat',label:'AI Chat',href:'chat.html'},
      {k:'voice',label:'Voice Mode',href:'voice.html'},
      {k:'memory',label:'Health Memory',href:'memory.html'},
      {k:'insights',label:'Insights',href:'insights.html'},
      {k:'nudges',label:'Nudges',href:'nudges.html'},
      {k:'appointments',label:'Appointments',href:'appointments.html'},
      {k:'lab',label:'Lab Reports',href:'lab.html'},
      {k:'emergency',label:'Emergency',href:'emergency.html'},
      {k:'settings',label:'Settings',href:'settings.html'},
    ].map(n=>({...n,ico:ICONS[n.k]}));
    const u=ARIA.user||{name:'User',plan:'Pro'};
    const initials=(u.name||u.full_name||'A').split(' ').map(s=>s[0]).slice(0,2).join('').toUpperCase();
    const sidebar=`
      <aside class="sidebar" id="sidebar">
        <div class="brand"><span class="logo">✦</span> ARIA</div>
        <svg class="vline" viewBox="0 0 220 24" preserveAspectRatio="none">
          <path d="M0 12 L40 12 L48 4 L56 20 L64 12 L120 12 L128 4 L136 20 L144 12 L220 12" stroke="#00d4c8" stroke-width="1.5" fill="none"/>
        </svg>
        <div class="status"><span class="dot"></span>Systems Active</div>
        <nav class="nav">
          ${nav.map(n=>`<a href="${n.href}" class="${activeKey===n.k?'active':''}"><span class="ico">${n.ico}</span>${n.label}</a>`).join('')}
        </nav>
        <div class="monitor">
          <div class="head">ARIA MONITORING</div>
          <div class="row"><span>Heart</span><span id="hrLive">72 BPM</span></div>
          <div class="row"><span>SpO₂</span><span>98%</span></div>
          <div class="meta">Last log: 2h ago</div>
        </div>
        <div class="profile">
          <div class="avatar">${initials}</div>
          <div class="info"><div class="name">${u.name||u.full_name||'User'}</div><div class="plan">${u.plan||'Pro'} Plan</div></div>
          <button class="logout" onclick="ARIA.logout()" title="Logout">⏻</button>
        </div>
      </aside>
      <button class="menu-btn" onclick="document.getElementById('sidebar').classList.toggle('open');document.getElementById('scrim').classList.toggle('show')">☰</button>
      <div class="scrim" id="scrim" onclick="document.getElementById('sidebar').classList.remove('open');this.classList.remove('show')"></div>
    `;
    const wrap=document.createElement('div');wrap.innerHTML=sidebar;
    document.body.insertBefore(wrap.firstElementChild,document.body.firstChild);
    // Append menu/scrim
    while(wrap.firstChild) document.body.insertBefore(wrap.firstChild,document.body.firstChild.nextSibling);

    // HR ticker
    let hr=72;
    setInterval(()=>{
      hr += Math.round((Math.random()-.5)*4);
      hr = Math.max(64, Math.min(82, hr));
      const el=document.getElementById('hrLive'); if(el) el.textContent=hr+' BPM';
    },2500);
  };

  // EKG canvas drawer
  ARIA.drawEKG = function(canvas, opts){
    opts=opts||{};
    const ctx=canvas.getContext('2d');
    const dpr=window.devicePixelRatio||1;
    function resize(){
      const r=canvas.getBoundingClientRect();
      canvas.width=r.width*dpr;canvas.height=r.height*dpr;
      ctx.scale(dpr,dpr);
    }
    resize();window.addEventListener('resize',()=>{ctx.setTransform(1,0,0,1,0,0);resize();});
    let offset=0;
    const W=()=>canvas.getBoundingClientRect().width;
    const H=()=>canvas.getBoundingClientRect().height;
    function pulse(x){
      const r=x%160; if(r<60) return 0;
      if(r<70) return -20; if(r<76) return 35; if(r<82) return -15; if(r<92) return 5; return 0;
    }
    function tick(){
      const w=W(),h=H();
      ctx.clearRect(0,0,w,h);
      ctx.strokeStyle='rgba(14,165,233,0.5)';ctx.lineWidth=1.25;ctx.shadowBlur=0;
      ctx.beginPath();
      for(let x=0;x<w;x++){
        const y=h/2 + pulse(x+offset);
        if(x===0) ctx.moveTo(x,y); else ctx.lineTo(x,y);
      }
      ctx.stroke();
      offset+=2;requestAnimationFrame(tick);
    }
    tick();
  };

  // Sparkline
  ARIA.spark = function(canvas, data, color){
    const ctx=canvas.getContext('2d');
    const dpr=window.devicePixelRatio||1;
    const r=canvas.getBoundingClientRect();
    canvas.width=r.width*dpr;canvas.height=r.height*dpr;ctx.scale(dpr,dpr);
    const w=r.width,h=r.height;
    const min=Math.min(...data),max=Math.max(...data),range=max-min||1;
    ctx.strokeStyle=color||'#00d4c8';ctx.lineWidth=1.5;ctx.beginPath();
    data.forEach((v,i)=>{const x=(i/(data.length-1))*w;const y=h-((v-min)/range)*(h-4)-2;if(i===0)ctx.moveTo(x,y);else ctx.lineTo(x,y);});
    ctx.stroke();
    // fill
    ctx.lineTo(w,h);ctx.lineTo(0,h);ctx.closePath();
    const grad=ctx.createLinearGradient(0,0,0,h);grad.addColorStop(0,(color||'#00d4c8')+'66');grad.addColorStop(1,'transparent');
    ctx.fillStyle=grad;ctx.fill();
  };

  // Animated count up
  ARIA.countUp = function(el, target, dur){
    dur=dur||1200;const start=performance.now();const from=0;
    function step(t){const p=Math.min(1,(t-start)/dur);const v=Math.round(from+(target-from)*(1-Math.pow(1-p,3)));el.textContent=v;if(p<1)requestAnimationFrame(step);}
    requestAnimationFrame(step);
  };

  // Date pill
  ARIA.todayPill = function(){
    const d=new Date();
    const opts={weekday:'short',month:'short',day:'numeric'};
    return d.toLocaleDateString('en-US',opts);
  };

  // API Helper
window.apiFetch = async function (endpoint, options = {}) {
    const token = localStorage.getItem("aria_token");

    const headers = {
        "Content-Type": "application/json",
        ...(options.headers || {})
    };

    if (token) {
        headers["Authorization"] = `Bearer ${token}`;
    }

    const response = await fetch(
        `http://127.0.0.1:8000/api/v1${endpoint}`,
        {
            ...options,
            headers: headers
        }
    );

    if (!response.ok) {
        let errorMessage = `Request failed: ${response.status}`;

        try {
            const errorData = await response.json();
            errorMessage =
                errorData.detail ||
                errorData.message ||
                errorMessage;
        } catch (e) {
            // Ignore JSON parsing error
        }

        throw new Error(errorMessage);
    }

    return await response.json();
  };
})();


