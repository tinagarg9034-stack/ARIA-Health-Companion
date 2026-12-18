async function loadInsights() {

    try {

        const response = await apiFetch(
            "/insights/insights/patterns"
        );

        console.log(response);

        const data = response.data;

        updateInsightsUI(data);

    } catch (error) {

        console.error(
            "Insights Load Error:",
            error
        );

        ARIA.toast(
            "Failed to load insights"
        );
    }
}
function updateInsightsUI(data) {

    // Wellness Score
    const scoreElement =
        document.querySelector(
            ".donut text"
        );

    if (scoreElement) {

        scoreElement.textContent =
            data.wellness_score || 0;
            window.latestWellnessScore = data.wellness_score || 0;
            
    }

    // Reality Check Text
    const realityText =
        document.querySelector(
            ".reality-left h2"
        );

    if (
        realityText &&
        data.generated_insights?.length
    ) {

        realityText.textContent =
            data.generated_insights[0];
    }

    // Status Badge
    const statusBadge =
        document.querySelector(
            ".badge.amber"
        );

    if (statusBadge) {

        statusBadge.textContent =
            data.anomaly_detected
                ? "Status: Warning"
                : "Status: Stable";
    }
    const clinicalSummary =
    document.querySelector(
        ".narrative p"
    );

if (
    clinicalSummary &&
    data.generated_insights?.length
) {

    clinicalSummary.textContent =
        data.generated_insights.join(" ");
}
}

ARIA.renderShell('insights');

// Lang/period toggle
document.querySelectorAll('.lang-toggle button').forEach(b=>b.onclick=function(){document.querySelectorAll('.lang-toggle button').forEach(x=>x.classList.remove('active'));this.classList.add('active');ARIA.toast('Period: '+this.dataset.p+' days');});

// Trend mini lines
document.querySelectorAll('canvas.trend').forEach(c=>{
  const d=c.dataset.d.split(',').map(Number);
  const ctx=c.getContext('2d');const dpr=devicePixelRatio||1;
  const r=c.getBoundingClientRect();c.width=r.width*dpr;c.height=r.height*dpr;ctx.scale(dpr,dpr);
  const W=r.width,H=r.height,P=12;
  const min=Math.min(...d),max=Math.max(...d),rg=max-min||1;
  const pts=d.map((v,i)=>({x:P+(i/(d.length-1))*(W-2*P),y:H-P-((v-min)/rg)*(H-2*P)}));
  // bezier curve
  ctx.strokeStyle=c.dataset.c;ctx.lineWidth=2.5;ctx.beginPath();ctx.moveTo(pts[0].x,pts[0].y);
  for(let i=0;i<pts.length-1;i++){const cp1x=pts[i].x+(pts[i+1].x-pts[i].x)/2;ctx.bezierCurveTo(cp1x,pts[i].y,cp1x,pts[i+1].y,pts[i+1].x,pts[i+1].y);}
  ctx.stroke();
  // fill
  ctx.lineTo(pts[pts.length-1].x,H);ctx.lineTo(pts[0].x,H);ctx.closePath();
  const g=ctx.createLinearGradient(0,0,0,H);g.addColorStop(0,c.dataset.c+'66');g.addColorStop(1,'transparent');ctx.fillStyle=g;ctx.fill();
  // dots
  pts.forEach(p=>{ctx.beginPath();ctx.arc(p.x,p.y,3,0,Math.PI*2);ctx.fillStyle=c.dataset.c;ctx.fill();});
});

// Radar chart
(function(){
  const c=document.getElementById('radar');const ctx=c.getContext('2d');const dpr=devicePixelRatio||1;
  const r=c.getBoundingClientRect();c.width=r.width*dpr;c.height=r.height*dpr;ctx.scale(dpr,dpr);
  const W=r.width,H=r.height,cx=W/2,cy=H/2,R=Math.min(W,H)/2-50;
  const axes=['Sleep','Hydration','Activity','Nutrition','Mental','Respiratory'];
  const cur=[
  68,
  52,
  window.latestWellnessScore || 82,
  72,
  80,
  62
];;const last=[70,80,60,68,72,75];
  const N=axes.length;
  function draw(prog){
    ctx.clearRect(0,0,W,H);
    // grid
    for(let lvl=1;lvl<=5;lvl++){
      ctx.strokeStyle='rgba(255,255,255,'+(.04+lvl*0.01)+')';ctx.beginPath();
      for(let i=0;i<N;i++){const a=-Math.PI/2+i*2*Math.PI/N;const x=cx+Math.cos(a)*R*lvl/5;const y=cy+Math.sin(a)*R*lvl/5;if(i===0)ctx.moveTo(x,y);else ctx.lineTo(x,y);}
      ctx.closePath();ctx.stroke();
    }
    // axes lines + labels
    for(let i=0;i<N;i++){const a=-Math.PI/2+i*2*Math.PI/N;const x=cx+Math.cos(a)*R;const y=cy+Math.sin(a)*R;
      ctx.strokeStyle='rgba(255,255,255,.05)';ctx.beginPath();ctx.moveTo(cx,cy);ctx.lineTo(x,y);ctx.stroke();
      ctx.fillStyle='#7eb8d4';ctx.font='11px Outfit';ctx.textAlign='center';ctx.fillText(axes[i],cx+Math.cos(a)*(R+22),cy+Math.sin(a)*(R+22)+4);
    }
    function poly(data,fill,stroke,dash){
      ctx.beginPath();
      for(let i=0;i<N;i++){const a=-Math.PI/2+i*2*Math.PI/N;const v=data[i]/100*R*prog;const x=cx+Math.cos(a)*v;const y=cy+Math.sin(a)*v;if(i===0)ctx.moveTo(x,y);else ctx.lineTo(x,y);}
      ctx.closePath();
      if(fill){ctx.fillStyle=fill;ctx.fill();}
      ctx.strokeStyle=stroke;ctx.lineWidth=2;
      if(dash) ctx.setLineDash([5,4]); else ctx.setLineDash([]);
      ctx.stroke();ctx.setLineDash([]);
    }
    poly(last,'rgba(74,158,255,.08)','rgba(74,158,255,.6)',true);
    poly(cur,'rgba(0,212,200,.18)','rgba(0,212,200,.95)');
    // points
    for(let i=0;i<N;i++){const a=-Math.PI/2+i*2*Math.PI/N;const v=cur[i]/100*R*prog;ctx.fillStyle='#00d4c8';ctx.beginPath();ctx.arc(cx+Math.cos(a)*v,cy+Math.sin(a)*v,4,0,Math.PI*2);ctx.fill();}
  }
  let p=0;function tick(){p=Math.min(1,p+.04);draw(p);if(p<1)requestAnimationFrame(tick);}tick();
})();
loadInsights();
