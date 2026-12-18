ARIA.renderShell('settings');
const u=ARIA.user||{name:'Aryan Mehra',email:'aryan@example.com'};
document.getElementById('iName').value=u.name;
document.getElementById('iEmail').value=u.email;
document.getElementById('profName').textContent=u.name;
document.getElementById('profEmail').textContent=u.email;
document.getElementById('bigAv').textContent=u.name.split(' ').map(s=>s[0]).slice(0,2).join('');
window.saveProfile=()=>{
  const name=document.getElementById('iName').value;const email=document.getElementById('iEmail').value;
  localStorage.setItem('aria_user',JSON.stringify({...u,name,email}));
  ARIA.toast('Profile saved ✓');setTimeout(()=>location.reload(),700);
};
// Active link on scroll
document.querySelectorAll('.set-link').forEach(a=>a.onclick=()=>{document.querySelectorAll('.set-link').forEach(x=>x.classList.remove('active'));a.classList.add('active');});
