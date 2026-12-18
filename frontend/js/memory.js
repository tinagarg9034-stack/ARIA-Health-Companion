ARIA.renderShell('memory');

const ICON={symptom:'🤒',habit:'💧',mood:'😌',medication:'💊',milestone:'🎯'};
let entries = [];

function hoursAgo(h){const d=new Date();d.setHours(d.getHours()-h);return d;}
function daysAgo(d,h){const x=new Date();x.setDate(x.getDate()-d);x.setHours(h,0,0,0);return x;}

let filter='all',search='',sort='Newest first';
function render(){
  const tl=document.getElementById('timeline');tl.innerHTML='';
  let list=entries.filter(e=>(filter==='all'||e.type===filter)&&(!search||e.desc.toLowerCase().includes(search)));
  list=list.sort((a,b)=>{
    if(sort==='Oldest first') return a.date-b.date;
    if(sort==='By severity') return (b.sev||0)-(a.sev||0);
    return b.date-a.date;
  });
  const groups={Today:[],Yesterday:[],'This Week':[],Older:[]};
  const now=new Date();const today=now.toDateString();
  const y=new Date();y.setDate(y.getDate()-1);const yest=y.toDateString();
  list.forEach(e=>{
    const ds=e.date.toDateString();
    if(ds===today) groups.Today.push(e);
    else if(ds===yest) groups.Yesterday.push(e);
    else if((now-e.date)<7*86400000) groups['This Week'].push(e);
    else groups.Older.push(e);
  });
  Object.entries(groups).forEach(([k,arr])=>{
    if(!arr.length) return;
    const g=document.createElement('div');g.className='t-group';
    g.innerHTML=`<h4>${k}</h4>`+arr.map(e=>`
      <div class="t-entry"><div class="t-card ${e.type}">
        <div class="top"><div><span class="ico">${ICON[e.type]||'•'}</span><span class="badge ${badgeOf(e.type)}">${e.type}</span></div>
          <span class="ts">${e.date.toLocaleString([],{month:'short',day:'numeric',hour:'2-digit',minute:'2-digit'})}</span></div>
        <div class="desc">${e.desc}</div>
        ${e.sev?`<div class="sev">${[1,2,3,4,5].map(i=>`<i class="${i<=e.sev?'on':''}"></i>`).join('')}</div>`:''}
      </div></div>`).join('');
    tl.appendChild(g);
  });
}
function badgeOf(t){return t==='symptom'?'red':t==='habit'?'teal':t==='mood'?'purple':t==='medication'?'amber':'green';}

document.querySelectorAll('#filters .chip').forEach(c=>c.onclick=()=>{
  document.querySelectorAll('#filters .chip').forEach(x=>x.classList.remove('active'));
  c.classList.add('active');filter=c.dataset.f;render();
});
document.getElementById('searchInput').oninput=e=>{search=e.target.value.toLowerCase();render();};
document.getElementById('sortSel').onchange=e=>{sort=e.target.value;render();};

// Stats
ARIA.countUp(document.getElementById('s1'),entries.length);
ARIA.countUp(document.getElementById('s2'),entries.filter(e=>(new Date()-e.date)<7*86400000).length);
ARIA.countUp(document.getElementById('s3'),entries.filter(e=>e.type==='symptom').length);
ARIA.countUp(document.getElementById('s4'),5);

async function loadMemory() {

  try {

    const response =
      await apiFetch(
        "/memory/memory/recent"
      );

    console.log(response);

    entries =
      response.data.map(item => ({

        type:
          item.memory_type || "habit",

        desc:
          item.content || "No content",

        sev:
          item.severity || null,

        date:
          new Date(item.created_at)

      }));

    render();

  } catch (error) {

    console.error(
      "Memory Load Error:",
      error
    );

    ARIA.toast(
      "Failed to load memory",
      "error"
    );
  }
}

loadMemory();

// Modal
document.querySelectorAll('.t-btn').forEach(b=>b.onclick=()=>{document.querySelectorAll('.t-btn').forEach(x=>x.classList.remove('active'));b.classList.add('active');document.getElementById('sevWrap').style.display=b.dataset.type==='symptom'?'block':'none';});
document.getElementById(
  'saveLog'
).onclick = async () => {

  const desc =
    document.getElementById(
      'logDesc'
    ).value.trim();

  if (!desc) {

    return ARIA.toast(
      'Please add a description',
      'error'
    );
  }

  const type =
    document.querySelector(
      '.t-btn.active'
    ).dataset.type;

  const sev =
    type === 'symptom'
      ? Number(
          document.getElementById(
            'sev'
          ).value
        )
      : null;

  try {

    await apiFetch(
      "/memory/memory/create",
      {
        method: "POST",

        body: JSON.stringify({

          content: desc,

          memory_type: type,

          severity: sev
        })
      }
    );

    document.getElementById(
      'addModal'
    ).classList.remove('open');

    document.getElementById(
      'logDesc'
    ).value = '';

    ARIA.toast(
      '✓ Saved to health memory'
    );

    loadMemory();

  } catch (error) {

    console.error(
      "Save Memory Error:",
      error
    );

    ARIA.toast(
      "Failed to save memory",
      "error"
    );
  }
};
