ARIA.renderShell('nudges');
let nudges=[];
async function loadNudges() {

    try {

        const response = await apiFetch(
            "/nudges/nudges/recommendations"
        );

        console.log(response);

        nudges =
            response.data.recommendations;

        render();

    } catch (error) {

        console.error(
            "Nudges Error:",
            error
        );

        ARIA.toast(
            "Failed to load nudges"
        );
    }
}

// Simulate fetching nudges from an API

function render(){
  const host=document.getElementById('nudgeList');host.innerHTML='';
  nudges.forEach((n,i)=>{
    const el=document.createElement('div');el.className='nudge-row '+n.cls;el.dataset.i=i;
    el.innerHTML=`<div class="ic">${getIcon(n.category)}</div>
      <div class="body"><div class="pri">${n.priority}</div><div class="msg">${n.title}</div><div class="why">${n.message}</div>${n.snoozedUntil?`<div class="snoozed">💤 Snoozed · <span data-c="${n.snoozedUntil}">--:--</span> remaining</div>`:''}</div>
      <div class="actions">
        <button class="btn" onclick="done(${i})">✓ Done</button>
        <button class="btn" onclick="snooze(${i})">💤 Snooze 1h</button>
      </div>`;
    host.appendChild(el);
  });
}
function getIcon(category) {

    if (category === "hydration")
        return "💧";

    if (category === "activity")
        return "🚶";

    if (category === "sleep")
        return "😴";

    if (category === "medication")
        return "💊";

    return "✨";
}
window.done=function(i){
  const el=document.querySelector(`.nudge-row[data-i="${i}"]`);
  el.classList.add('swipe');
  setTimeout(()=>{el.remove();ARIA.toast('Nice — nudge completed ✓');},300);
};
window.snooze=function(i){
  nudges[i].snoozedUntil=Date.now()+60*60*1000;render();ARIA.toast('Snoozed for 1 hour');
};
render();

// Snooze countdown
setInterval(()=>{
  document.querySelectorAll('[data-c]').forEach(el=>{
    const t=+el.dataset.c;const r=t-Date.now();if(r<=0){el.parentElement.style.display='none';return;}
    const m=String(Math.floor(r/60000)).padStart(2,'0');const s=String(Math.floor(r/1000)%60).padStart(2,'0');
    el.textContent=m+':'+s;
  });
},1000);

// Day timeline
(function(){
  const tl=document.getElementById('dayTimeline');
  const html=['<div class="dt-axis"></div>'];
  const startH=6,endH=22;
  for(let h=startH;h<=endH;h+=2){const pct=(h-startH)/(endH-startH)*100;html.push(`<div class="dt-hour" style="left:${pct}%">${h}:00</div>`);}
  const sched=[{h:9.7,c:'red',l:'Mask alert'},{h:10.25,c:'amber',l:'Water'},{h:13,c:'',l:'Vit D3'},{h:16.5,c:'purple',l:'Stretch'},{h:22.5,c:'purple',l:'Wind down'}];
  sched.forEach(s=>{const pct=(s.h-startH)/(endH-startH)*100;html.push(`<div class="dt-dot ${s.c}" style="left:${pct}%"><div class="dt-tip">${s.l} · ${Math.floor(s.h)}:${String(Math.round((s.h%1)*60)).padStart(2,'0')}</div></div>`);});
  // NOW
  const now=new Date();const hf=now.getHours()+now.getMinutes()/60;
  const np=Math.max(0,Math.min(100,(hf-startH)/(endH-startH)*100));
  html.push(`<div class="dt-now" style="left:${np}%"></div>`);
  tl.innerHTML=html.join('');
})();

// Frequency selector
document.querySelectorAll('.freq').forEach(b=>b.onclick=()=>{document.querySelectorAll('.freq').forEach(x=>x.classList.remove('active'));b.classList.add('active');});
loadNudges();
