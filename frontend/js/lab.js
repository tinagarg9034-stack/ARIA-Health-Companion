ARIA.renderShell('lab');
const reports=[
  {name:'Blood_Report_May2026.pdf',type:'Blood',ico:'📕',color:'rgba(255,82,82,.2)',date:'May 4, 2026'},
  {name:'Vitamin_D_Test.pdf',type:'Blood',ico:'📕',color:'rgba(255,82,82,.2)',date:'Apr 28, 2026'},
  {name:'Chest_Xray.jpg',type:'Imaging',ico:'🖼',color:'rgba(74,158,255,.2)',date:'Apr 12, 2026'},
  {name:'Prescription_Mar.pdf',type:'Prescription',ico:'📄',color:'rgba(255,171,64,.2)',date:'Mar 28, 2026'},
];
function renderReports(filter){
  const host=document.getElementById('reports');
  host.innerHTML=reports.filter(r=>filter==='all'||r.type===filter).map(r=>`
    <div class="lab-card"><div class="ft"><div class="ico" style="background:${r.color}">${r.ico}</div>
      <div style="flex:1;min-width:0"><div class="nm">${r.name}</div><div class="meta">${r.date} · ${r.type}</div></div>
      <span class="badge teal">Analyzed</span></div>
      <div class="acts"><button class="btn">View</button><button class="btn">Download</button><button class="btn">Delete</button></div>
    </div>`).join('');
}
renderReports('all');
document.querySelectorAll('.chip').forEach(c=>c.onclick=()=>{document.querySelectorAll('.chip').forEach(x=>x.classList.remove('active'));c.classList.add('active');renderReports(c.dataset.f);});

// Drop
const drop=document.getElementById('drop'),fi=document.getElementById('file');
drop.onclick=()=>fi.click();
['dragover','dragenter'].forEach(e=>drop.addEventListener(e,ev=>{ev.preventDefault();drop.classList.add('over');}));
['dragleave','drop'].forEach(e=>drop.addEventListener(e,ev=>{ev.preventDefault();drop.classList.remove('over');}));
drop.addEventListener('drop',e=>{if(e.dataTransfer.files[0]) handleUpload(e.dataTransfer.files[0]);});
fi.onchange=e=>{if(e.target.files[0]) handleUpload(e.target.files[0]);};

function handleUpload(f){
  const wrap=document.getElementById('progressWrap');wrap.style.display='block';
  const fill=document.getElementById('progFill'),lab=document.getElementById('progLabel');
  let p=0;const id=setInterval(()=>{p+=8+Math.random()*10;if(p>=100){p=100;clearInterval(id);lab.textContent='ARIA is analyzing your report...';setTimeout(showAnalysis,1300);}fill.style.width=p+'%';},120);
  function showAnalysis(){
    wrap.style.display='none';fill.style.width='0';
    document.getElementById('analyzed').innerHTML=`
      <div class="analysis"><div class="row" style="border:none;padding-bottom:14px"><h4>📄 ${f.name}</h4><span class="badge teal">✓ Analyzed</span></div>
        <div class="htitle">ARIA ANALYSIS</div>
        <div class="row"><span><span class="ok">✓</span> Hemoglobin</span><span class="mono">13.8 g/dL · Normal</span></div>
        <div class="row"><span><span class="warn">⚠</span> Vitamin D</span><span class="mono warn">18 ng/mL · Below Normal</span></div>
        <div class="row"><span><span class="ok">✓</span> Blood Sugar</span><span class="mono">92 mg/dL · Normal</span></div>
        <div class="row"><span><span class="warn">⚠</span> Iron</span><span class="mono warn">55 μg/dL · Slightly Low</span></div>
        <p style="margin-top:14px;color:var(--text-secondary);font-size:13px;line-height:1.5"><b style="color:var(--text-primary)">Summary:</b> Your Vitamin D and iron levels are slightly below optimal. ARIA recommends 15 minutes of morning sunlight, iron-rich foods (spinach, lentils), and a recheck in 4 weeks.</p>
        <div class="row gap8" style="border:none;padding-top:14px"><a href="/chat.html" class="btn btn-primary">Ask ARIA about this</a><button class="btn" onclick="ARIA.toast('✓ Saved to memory')">Save to Memory</button></div>
      </div>`;
    ARIA.toast('Report analyzed ✦');
  }
}
