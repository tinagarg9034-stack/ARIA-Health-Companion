window.addEventListener('DOMContentLoaded',()=>{ 
ARIA.renderShell('chat');
const messagesEl=document.getElementById('messages');
const composer=document.getElementById('composer');
const sendBtn=document.getElementById('sendBtn');
let conversationId =localStorage.getItem('aria_conversation_id')||null;

function ts(){return new Date().toLocaleTimeString([],{hour:'2-digit',minute:'2-digit'})}
function render(m){
  if(m.type==='typing'){
    const el=document.createElement('div');el.className='typing';el.id='typing';
    el.innerHTML='<span></span><span></span><span></span>';
    messagesEl.appendChild(el);
  } else {
    const el=document.createElement('div');
    el.className='msg '+(m.role||'aria')+(m.kind?' '+m.kind:'');
    let html='';
    if(m.kind==='symptom') html+='<span class="chip">⚠ Symptom Logged</span>';
    if(m.kind==='tip') html+='<span class="chip">💡 Health Insight</span>';
    if(m.kind==='lab') html+='<span class="chip">📄 Lab Report Analyzed</span>';
    if(m.kind==='emergency') html+='<span class="chip">🚨 Emergency</span>';
    html+=m.text;
    if(m.kind==='emergency') html+='<div class="mt16"><a href="tel:112" class="btn btn-danger">📞 Call 112</a></div>';
    if(m.file){html+=`<div class="file-card"><div class="fi" style="background:${m.file.color}">${m.file.icon}</div><div><div>${m.file.name}</div><div style="color:var(--text-muted);font-size:10px">${m.file.size}</div></div></div>`;}
    if(m.lab) html+=`<div class="lab-result">
      <div class="row"><span>✓ Hemoglobin</span><span class="mono">13.8 g/dL · Normal</span></div>
      <div class="row"><span>⚠ Vitamin D</span><span class="mono" style="color:var(--vital-amber)">18 ng/mL · Low</span></div>
      <div class="row"><span>✓ Blood Sugar</span><span class="mono">92 mg/dL · Normal</span></div>
      <div class="row"><span>⚠ Iron</span><span class="mono" style="color:var(--vital-amber)">55 μg/dL · Low</span></div>
    </div>`;
    html+='<span class="ts">'+ts()+'</span>';
    el.innerHTML=html;
    messagesEl.appendChild(el);
  }
  messagesEl.scrollTop=messagesEl.scrollHeight;
}
function removeTyping(){const t=document.getElementById('typing');if(t)t.remove();}

render({
  role:'aria',
  text:'Hello ✦ I am ARIA, your AI health companion. How are you feeling today?'
});
// REAL AI SEND FLOW
async function send(text){

  text = text || composer.value.trim();

  if(!text) return;

  // USER MESSAGE
  render({
    role:'user',
    text:text
  });

  composer.value='';
  composer.style.height='auto';

  // SHOW TYPING
  render({
    type:'typing'
  });

  sendBtn.disabled = true;

  try{

    const response = await apiFetch(
      '/chat/chat/message',
      {
        method:'POST',

        body:JSON.stringify({

          message:text,

          language:'en',

          conversation_id:conversationId,

          voice_enabled:false,

          metadata:{
            source:'aria-web',
            platform:'web'
          }
        })
      }
    );

    removeTyping();

    sendBtn.disabled = false;

    console.log(
      'AI RESPONSE:',
      response
    );

    // SAVE CONVERSATION
    if(response.conversation_id){

      conversationId =
        response.conversation_id;

      localStorage.setItem(
        'aria_conversation_id',
        conversationId
      );
    }

    // MESSAGE TYPE
    let kind = 'tip';

    if(
      response.emergency_detected
    ){
      kind = 'emergency';
    }

    else if(
      /pain|fever|headache|cough/i
      .test(text)
    ){
      kind = 'symptom';
    }

    render({
      role:'aria',

      kind:kind,

      text:
        response.response
        ||
        'No AI response generated.'
    });

  }catch(error){

    removeTyping();

    sendBtn.disabled = false;

    console.error(
      'CHAT ERROR:',
      error
    );

    render({
      role:'aria',

      kind:'emergency',

      text:
      'Unable to connect to ARIA backend.'
    });
  }
}
if(sendBtn){

  sendBtn.addEventListener(
    'click',
    ()=>send()
  );

}
composer.addEventListener('keydown',e=>{
  if(e.key==='Enter'&&!e.shiftKey){e.preventDefault();send(composer.value);}
});
composer.addEventListener('input',()=>{composer.style.height='auto';composer.style.height=Math.min(120,composer.scrollHeight)+'px';});

// Lang toggle
document.querySelectorAll('.lang-toggle button').forEach(b=>b.onclick=()=>{
  document.querySelectorAll('.lang-toggle button').forEach(x=>x.classList.remove('active'));
  b.classList.add('active');ARIA.toast('Language: '+b.dataset.l);
});

// Attach
const drop=document.getElementById('dropzone');
const fi=document.getElementById('fileInput');
document.getElementById('attachBtn').onclick=()=>{drop.classList.toggle('show');};
drop.onclick=()=>fi.click();
['dragover','dragenter'].forEach(e=>drop.addEventListener(e,ev=>{ev.preventDefault();drop.style.background='rgba(0,212,200,.12)';}));
['dragleave','drop'].forEach(e=>drop.addEventListener(e,ev=>{ev.preventDefault();drop.style.background='';}));
drop.addEventListener('drop',e=>{handleFiles(e.dataTransfer.files);});
fi.addEventListener('change',e=>handleFiles(e.target.files));
function handleFiles(files){
  if(!files.length) return;
  const f=files[0];
  const ext=(f.name.split('.').pop()||'').toLowerCase();
  const meta=ext==='pdf'?{icon:'📕',color:'rgba(255,82,82,.2)'}:/jpg|jpeg|png|gif/.test(ext)?{icon:'🖼',color:'rgba(74,158,255,.2)'}:{icon:'📄',color:'rgba(255,171,64,.2)'};
  const sz=(f.size/1024).toFixed(1)+' KB';
  render({role:'user',text:'Uploading lab report...',file:{name:f.name,size:sz,...meta}});
  drop.classList.remove('show');
  render({type:'typing'});
  setTimeout(()=>{
    removeTyping();
    render({role:'aria',kind:'lab',text:'I\'ve analyzed your report. Here\'s a quick breakdown:',lab:true});
    setTimeout(()=>render({role:'aria',text:'Your Vitamin D and Iron are slightly below optimal. I recommend morning sunlight (15 min) and iron-rich foods like spinach. Want me to draft a 2-week plan?'}),900);
  },1500);
}

// Quick log
document.querySelectorAll('.ql').forEach(b=>b.onclick=()=>{
  ARIA.toast('✓ '+b.dataset.t+' logged successfully');
});

// ===============================
// DYNAMIC ENVIRONMENT DATA
// ===============================

const WEATHER_API_KEY ="02838f290abf01b1672f42441d45ca86";

// DOM elements
const locationEl =
document.querySelector('.mini .row span');

const tempEl =
document.querySelectorAll('.mini .row span')[1];

const aqiBadge =
document.querySelector('.badge.amber');

const uvText =
document.querySelectorAll('.mono')[1];

async function loadEnvironmentData(){

  try{

    navigator.geolocation.getCurrentPosition(
      async(position)=>{

        const lat = position.coords.latitude;
        const lon = position.coords.longitude;

        // =========================
        // WEATHER API
        // =========================

        const weatherRes = await fetch(
          `https://api.openweathermap.org/data/2.5/weather?lat=${lat}&lon=${lon}&appid=${WEATHER_API_KEY}&units=metric`
        );

        const weatherData =
        await weatherRes.json();

        // =========================
        // AIR POLLUTION API
        // =========================

        const aqiRes = await fetch(
          `https://api.openweathermap.org/data/2.5/air_pollution?lat=${lat}&lon=${lon}&appid=${WEATHER_API_KEY}`
        );

        const aqiData =
        await aqiRes.json();

        // =========================
// REAL LOCATION NAME
// =========================

const geoRes = await fetch(
  `https://nominatim.openstreetmap.org/reverse?format=json&lat=${lat}&lon=${lon}`
);

const geoData =
await geoRes.json();

const city =
geoData.address.city ||
geoData.address.town ||
geoData.address.village ||
geoData.address.hamlet ||
geoData.address.county ||
"Unknown";


        const temp =
        weatherData.main?.temp || "--";

        const aqi =
        aqiData.list?.[0]?.main?.aqi || "--";

        // AQI mapping
        const aqiMap = {
          1:"Good",
          2:"Fair",
          3:"Moderate",
          4:"Poor",
          5:"Very Poor"
        };

        locationEl.innerText =
        `📍 ${city}`;

        tempEl.innerText =
        `${Math.round(temp)}°C`;

        aqiBadge.innerText =
        `${aqi} ${aqiMap[aqi] || ''}`;

        

const uvRes = await fetch(
  `https://api.openuv.io/api/v1/uv?lat=${lat}&lng=${lon}`,
  {
    headers:{
      'x-access-token':'openuv-kg3rmpcubvur-io'
    }
  }
);

const uvData =
await uvRes.json();
console.log('UV Data:', uvData);
const uv =
Number(uvData?.result?.uv);


    let uvLevel = 'Low';

    if(uv >= 3)
        uvLevel = 'Moderate';

    if(uv >= 6)
        uvLevel = 'High';

    if(uv >= 8)
        uvLevel = 'Very High';

    if(uv >= 11)
        uvLevel = 'Extreme';

    uvText.innerText =
    `${uv.toFixed(1)} ${uvLevel}`;

  

    uvText.innerText =
    'Unavailable';
},

      

      (error)=>{

        console.error(
          "Location Error:",
          error
        );

      }
    );

  }catch(error){

    console.error(
      "Environment Load Error:",
      error
    );

  }
}

// LOAD ENVIRONMENT
loadEnvironmentData();
window.clearChat = function(){

  messagesEl.innerHTML='';

  render({
    role:'aria',
    text:'Chat cleared. How can I help you?'
  });

}
});


