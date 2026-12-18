

ARIA.renderShell('voice');
ARIA.drawEKG(document.getElementById('vEKG'));

const orb = document.getElementById('orb');
const state = document.getElementById('vState');
const mic = document.getElementById('micBtn');
const messages = document.getElementById('vMessages');
const counter = document.getElementById('msgCount');
const timerEl = document.getElementById('vTimer');
const input = document.getElementById('vInput');

let listening = false;
let count = 0;
let start = Date.now();
let mediaRecorder;
let audioChunks = [];
let voiceSessionId = null;
let currentAudio = null;
let isSpeaking = false;

// ── TIMER ──────────────────────────────────────────
function tick(){
  const s = Math.floor((Date.now() - start) / 1000);
  const m = String(Math.floor(s / 60)).padStart(2,'0');
  const ss = String(s % 60).padStart(2,'0');
  timerEl.textContent = m + ':' + ss;
}
setInterval(tick, 1000);

// ── STATE ──────────────────────────────────────────
function setState(s){
  state.textContent = s;
  orb.classList.remove('listening','speaking','emerg');
  if(s === 'Listening...') orb.classList.add('listening');
  if(s === 'Speaking...') orb.classList.add('speaking');
}

// ── ADD MESSAGE ────────────────────────────────────
function add(role, text, kind){
  const el = document.createElement('div');
  el.className = 'msg ' + role + (kind ? ' ' + kind : '');
  el.textContent = text;
  messages.appendChild(el);
  messages.scrollTop = messages.scrollHeight;
  count++;
  counter.textContent = count;
}

// ── CLEAN TEXT (strip HTML & markdown) ────────────
function cleanText(text){
  const el = document.createElement('textarea');
  el.innerHTML = text;
  return el.value
    .replace(/[*_`#]/g, '')
    .replace(/\s+/g, ' ')
    .trim();
}

// ── RESET MIC STATE ────────────────────────────────
function resetMic(){
  isSpeaking = false;
  currentAudio = null;
  listening = false;
  mic.classList.remove('on');
  document.getElementById('micIcon').textContent = '🎙';
  setState('Ready to listen');
}

// ── START SESSION ──────────────────────────────────
async function startVoiceSession(){
  try{
    const data = await apiFetch('/voice/voice/session/start',{
      method: 'POST',
      body: JSON.stringify({ language: "en" })
    });
    voiceSessionId = data.session_id || "default";
    console.log("SESSION STARTED:", voiceSessionId);
  }catch(err){
    console.error("Session error:", err);
    voiceSessionId = "default";
  }
}

// ── MIC BUTTON ─────────────────────────────────────
mic.onclick = async () => {

  // Stop speaking if ARIA is speaking
  if(isSpeaking){
    window.speechSynthesis.cancel();
    if(currentAudio){
      currentAudio.pause();
    }
    resetMic();
    return;
  }

  listening = !listening;
  mic.classList.toggle('on', listening);
  document.getElementById('micIcon').textContent = listening ? '⏹' : '🎙';

  if(listening){
    setState('Listening...');
    try{
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      mediaRecorder = new MediaRecorder(stream);
      audioChunks = [];

      mediaRecorder.ondataavailable = e => {
        if(e.data.size > 0) audioChunks.push(e.data);
      };

      mediaRecorder.onstop = async () => {
        stream.getTracks().forEach(t => t.stop());
        setState('Processing...');
        const blob = new Blob(audioChunks, { type: 'audio/webm' });
        await sendAudioToBackend(blob);
      };

      mediaRecorder.start();

    }catch(err){
      console.error("Mic error:", err);
      ARIA.toast("Mic permission denied");
      listening = false;
      mic.classList.remove('on');
      document.getElementById('micIcon').textContent = '🎙';
      setState('Ready to listen');
    }

  }else{
    if(mediaRecorder && mediaRecorder.state !== 'inactive'){
      mediaRecorder.stop();
    }
  }
};

// ── SEND AUDIO ─────────────────────────────────────
async function sendAudioToBackend(audioBlob){
  try{
    const formData = new FormData();
    formData.append("audio", audioBlob, "voice.webm");
    formData.append("language", "en");

    const token = localStorage.getItem('aria_token');
    const res = await fetch(`${API_BASE_URL}/voice/voice/transcribe`,{
      method: 'POST',
      headers: { 'Authorization': `Bearer ${token}` },
      body: formData
    });

    if(!res.ok) throw new Error("Transcribe failed: " + res.status);

    const data = await res.json();
    console.log("TRANSCRIBE RESULT:", data);

    const userText = (data.data && data.data.text) || data.text || data.transcript || "";

    if(!userText || userText.trim() === ""){
      ARIA.toast("Could not hear you. Try again.");
      resetMic();
      return;
    }

    add('user', userText);
    await getAIResponse(userText);

  }catch(err){
    console.error("Transcribe error:", err);
    ARIA.toast("Could not transcribe. Try again.");
    resetMic();
  }
}

// ── GET AI RESPONSE ────────────────────────────────
async function getAIResponse(userText){
  try{
    setState('Thinking...');
    const token = localStorage.getItem('aria_token');
    const res = await fetch(`${API_BASE_URL}/voice/voice/respond`,{
      method: 'POST',
      headers:{
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${token}`
      },
      body: JSON.stringify({
        text: userText,
        language: "en",
        session_id: voiceSessionId || "default",
        conversation_id: "default",
        stream: false,
        metadata: {}
      })
    });

    const data = await res.json();
    const inner = data.data;

    // FIX 1: Clean the text and display it in chat
    const reply = cleanText(inner.text_response || inner.response || inner.text || "I'm here.");
    add('aria', reply);  // ← was missing, caused no text in chat

    const audioBase64 = inner.audio_response && inner.audio_response.audio_base64;

    // FIX 2: Only ONE audio path runs — base64 OR browser TTS, never both
    if(audioBase64){
      setState('Speaking...');
      isSpeaking = true;

      const binary = atob(audioBase64);
      const bytes = new Uint8Array(binary.length);
      for(let i = 0; i < binary.length; i++) bytes[i] = binary.charCodeAt(i);
      const blob = new Blob([bytes], { type: 'audio/mpeg' });

      currentAudio = new Audio(URL.createObjectURL(blob));

      // FIX 3: onerror falls back to TTS only if base64 audio actually fails to play
      currentAudio.onerror = () => {
        console.warn("Base64 audio failed, falling back to TTS");
        currentAudio = null;
        playTTS(reply);
      };

      currentAudio.onended = () => resetMic();
      currentAudio.play();

    } else {
      // No audio from backend — use browser TTS
      playTTS(reply);
    }

  }catch(err){
    console.error("AI error:", err);
    resetMic();
  }
}

// ── BROWSER TTS (single place, no duplication) ────
function playTTS(text){
  window.speechSynthesis.cancel(); // clear any leftover utterances
  setState('Speaking...');
  isSpeaking = true;
  const utter = new SpeechSynthesisUtterance(text);
  utter.lang = 'en-US';
  utter.onend = () => resetMic();
  window.speechSynthesis.speak(utter);
}

// ── TEXT INPUT ─────────────────────────────────────
input.addEventListener('keydown', e => {
  if(e.key === 'Enter' && input.value.trim()){
    const text = input.value.trim();
    input.value = '';
    add('user', text);
    getAIResponse(text);
  }
});

// ── BUTTONS ────────────────────────────────────────
document.getElementById('muteBtn').onclick = () => {
  if(mediaRecorder && mediaRecorder.state === 'recording'){
    mediaRecorder.stop();
    listening = false;
    mic.classList.remove('on');
    document.getElementById('micIcon').textContent = '🎙';
    setState('Ready to listen');
    ARIA.toast('Mic stopped');
  }
};

document.getElementById('spkBtn').onclick = () => {
  window.speechSynthesis.cancel();
  if(currentAudio){
    currentAudio.pause();
  }
  resetMic();
  ARIA.toast('Audio stopped');
};

document.querySelectorAll('.ql').forEach(b => b.onclick = () => ARIA.toast('✓ Logged'));

document.querySelectorAll('.lang-toggle button').forEach(b => b.onclick = function(){
  document.querySelectorAll('.lang-toggle button').forEach(x => x.classList.remove('active'));
  this.classList.add('active');
});

// ── INIT ───────────────────────────────────────────
add('aria', "Hi Aryan, I'm listening. How are you feeling today?");
startVoiceSession();
setState('Ready to listen')