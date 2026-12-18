ARIA.renderShell('appointments');
const DOCS={
  'General':['Dr. Priya Sharma','Dr. Rohit Kumar','Dr. Anjali Verma'],
  'Cardiologist':['Dr. Sanjay Iyer','Dr. Meera Nair','Dr. Vikram Joshi'],
  'Pulmonologist':['Dr. Asha Pillai','Dr. Karan Shah','Dr. Neha Gupta'],
  'Dermatologist':['Dr. Riya Kapoor','Dr. Aditya Bose','Dr. Sneha Rao'],
  'Neurologist':['Dr. Manish Tiwari','Dr. Pooja Desai','Dr. Aakash Menon'],
  'Psychiatrist':['Dr. Tara Krishnan','Dr. Hemant Singh','Dr. Ira Bhatt'],
};
const SLOTS=['09:00','10:00','11:00','14:00','15:00','16:00'];
const appts=[
  {doc:'Dr. Priya Sharma',spec:'General Physician',date:dateAt(0,10,30),loc:'Apollo Clinic, Mumbai',status:'Confirmed'},
  {doc:'Dr. Sanjay Iyer',spec:'Cardiologist',date:dateAt(4,15,0),loc:'Lilavati Hospital',status:'Pending'},
  {doc:'Dr. Riya Kapoor',spec:'Dermatologist',date:dateAt(12,11,0),loc:'Video Call',status:'Confirmed'},
];
const past=[
  {doc:'Dr. Asha Pillai',spec:'Pulmonologist',date:dateAt(-14,10,0),loc:'Hinduja Hospital',status:'Completed'},
  {doc:'Dr. Priya Sharma',spec:'General',date:dateAt(-30,9,30),loc:'Apollo Clinic',status:'Completed'},
];
function dateAt(d,h,m){const x=new Date();x.setDate(x.getDate()+d);x.setHours(h,m,0,0);return x;}

let viewMonth=new Date();viewMonth.setDate(1);
let selDay=new Date();
function renderCal(){
  document.getElementById('calMonth').textContent=viewMonth.toLocaleDateString([],{month:'long',year:'numeric'});
  const g=document.getElementById('calGrid');g.innerHTML='';
  const first=new Date(viewMonth);const startDow=first.getDay();
  const daysInMo=new Date(viewMonth.getFullYear(),viewMonth.getMonth()+1,0).getDate();
  for(let i=0;i<startDow;i++) g.insertAdjacentHTML('beforeend',`<div class="cal-cell muted"></div>`);
  for(let d=1;d<=daysInMo;d++){
    const dt=new Date(viewMonth.getFullYear(),viewMonth.getMonth(),d);
    const today=new Date();const isToday=dt.toDateString()===today.toDateString();
    const isSel=dt.toDateString()===selDay.toDateString();
    const has=appts.some(a=>a.date.toDateString()===dt.toDateString());
    g.insertAdjacentHTML('beforeend',`<div class="cal-cell ${isToday?'today':''} ${isSel?'sel':''} ${has?'has':''}" onclick="pickDay(${d})">${d}</div>`);
  }
}
window.moveMonth=function(n){viewMonth.setMonth(viewMonth.getMonth()+n);renderCal();};
window.pickDay=function(d){selDay=new Date(viewMonth.getFullYear(),viewMonth.getMonth(),d);renderCal();renderList();};

function renderList(){
  const today=new Date();today.setHours(0,0,0,0);
  const sel=new Date(selDay);sel.setHours(0,0,0,0);
  document.getElementById('dayLabel').textContent= sel.toDateString()===today.toDateString()?'Today':selDay.toLocaleDateString([],{month:'short',day:'numeric'});
  let list=appts.filter(a=>a.date.toDateString()===selDay.toDateString());
  if(!list.length) list=appts;
  document.getElementById('apptList').innerHTML=list.map(a=>`
    <div class="appt-card"><h4>${a.doc}</h4>
      <div class="meta">${a.spec}</div>
      <div class="meta mono">📅 ${a.date.toLocaleDateString([],{month:'short',day:'numeric',year:'numeric'})} · ${a.date.toLocaleTimeString([],{hour:'2-digit',minute:'2-digit'})}</div>
      <div class="meta">📍 ${a.loc}</div>
      <div class="row between"><span class="badge ${a.status==='Confirmed'?'teal':a.status==='Pending'?'amber':'red'}">● ${a.status}</span>
      <div class="row gap8"><button class="btn" onclick="ARIA.toast('Reschedule (demo)')">Reschedule</button><button class="btn" onclick="ARIA.toast('Cancelled')">Cancel</button></div></div>
    </div>`).join('');
}
renderCal();renderList();
document.getElementById('past').innerHTML=past.map(a=>`<div class="appt-card" style="border-left-color:var(--text-muted)"><h4>${a.doc}</h4><div class="meta">${a.spec} · ${a.date.toLocaleDateString()}</div><span class="badge teal" style="margin-top:8px;display:inline-block">● ${a.status}</span></div>`).join('');

// Booking
function fillDocs(){const sel=document.getElementById('doc');sel.innerHTML=DOCS[document.getElementById('spec').value].map(d=>`<option>${d}</option>`).join('');}
fillDocs();document.getElementById('spec').onchange=fillDocs;
const slotsHost=document.getElementById('slots');
slotsHost.innerHTML=SLOTS.map(s=>`<div class="slot" data-s="${s}">${s}</div>`).join('');
let slotSel=null;
slotsHost.onclick=e=>{const t=e.target.closest('.slot');if(!t)return;slotsHost.querySelectorAll('.slot').forEach(x=>x.classList.remove('sel'));t.classList.add('sel');slotSel=t.dataset.s;};
document.getElementById('bDate').valueAsDate=new Date(Date.now()+86400000);
document.getElementById('bookBtn').onclick=()=>{
  if(!slotSel) return ARIA.toast('Pick a time slot','error');
  const doc=document.getElementById('doc').value;
  const dt=document.getElementById('bDate').value;
  document.getElementById('okText').textContent=`${doc} on ${new Date(dt).toLocaleDateString([],{month:'short',day:'numeric'})} at ${slotSel}`;
  document.getElementById('okModal').classList.add('open');
};
