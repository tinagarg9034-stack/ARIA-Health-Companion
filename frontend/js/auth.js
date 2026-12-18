function togglePw(id,btn){
  const el=document.getElementById(id);
  if(el.type==='password'){el.type='text';btn.textContent='🙈';} else {el.type='password';btn.textContent='👁';}
}
function showErr(id,msg){const e=document.getElementById('err-'+id);if(e){e.textContent=msg||'';}
  const i=document.getElementById(id);if(i){msg?i.classList.add('error'):i.classList.remove('error');}}

// Login
const lf=document.getElementById('loginForm');
if(lf){
  ['email','password'].forEach(id=>{
    document.getElementById(id).addEventListener('input',()=>showErr(id,''));
  });
  lf.addEventListener('submit',async(e)=>{
    e.preventDefault();
    const email=document.getElementById('email').value.trim();
    const pw=document.getElementById('password').value;
    let ok=true;
    if(!/^\S+@\S+\.\S+$/.test(email)){showErr('email','Enter a valid email');ok=false;}
    if(pw.length<6){showErr('password','Min 6 characters');ok=false;}
    if(!ok) return;
    const btn=document.getElementById('signinBtn');
    btn.innerHTML='<span class="spinner"></span> Signing in...';btn.disabled=true;
    try {

    const response =
        await apiFetch(
            "/auth/login",
            {
                method: "POST",
                body: JSON.stringify({
                    email,
                    password: pw,
                }),
            }
        );
        console.log(response);
        alert(JSON.stringify(response));

    localStorage.setItem(
        "aria_token",
        response.data.access_token
    );

    localStorage.setItem(
        "aria_user",
        JSON.stringify(
            {name: response.data.user.full_name|| 'User',
            email:response.data.user.email}
        )
    );

    window.location.href =
        "./dashboard.html";

} catch (error) {

    const errBox =
        document.getElementById(
            "authErr"
        );

    errBox.style.display =
        "block";

    errBox.textContent =
        error.message ||
        "Login failed";

}
finally {
    btn.innerHTML = "Sign In";
    btn.disabled = false;
}
  });
}

// Signup
const sf=document.getElementById('signupForm');
if(sf){
  const pw=document.getElementById('password');
  const bar=document.getElementById('strengthBar');
  pw.addEventListener('input',()=>{
    let s=0; const v=pw.value;
    if(v.length>=6)s++; if(v.length>=10)s++; if(/[A-Z]/.test(v)&&/[a-z]/.test(v))s++; if(/\d/.test(v))s++; if(/[^A-Za-z0-9]/.test(v))s++;
    const pct=Math.min(100,s*20);
    bar.style.width=pct+'%';
    bar.style.background=s<=2?'var(--vital-red)':s<=3?'var(--vital-amber)':'var(--vital-green)';
  });
  ['name','email','password','confirm'].forEach(id=>document.getElementById(id).addEventListener('input',()=>showErr(id,'')));
  sf.addEventListener('submit',async(e)=>{
    e.preventDefault();
    const name=document.getElementById('name').value.trim();
    const email=document.getElementById('email').value.trim();
    const p=document.getElementById('password').value;
    const c=document.getElementById('confirm').value;
    const terms=document.getElementById('terms').checked;
    let ok=true;
    if(name.length<2){showErr('name','Enter your name');ok=false;}
    if(!/^\S+@\S+\.\S+$/.test(email)){showErr('email','Invalid email');ok=false;}
    if(p.length<6){showErr('password','Min 6 characters');ok=false;}
    if(p!==c){showErr('confirm','Passwords do not match');ok=false;}
    if(!terms){ARIA.toast('Please accept the terms','error');ok=false;}
    if(!ok) return;
    try {
      const response = await apiFetch("/auth/register", {
        method: "POST",
        body: JSON.stringify({ full_name: name, email: email, password: p })
      });
      localStorage.setItem("aria_token", response.data.access_token);
      localStorage.setItem("aria_user", JSON.stringify({
        name:name,
        email:email
      }));
      window.location.href = "./dashboard.html";
    } catch (error) {
      ARIA.toast("Signup failed", "error");
    }
  });
}
