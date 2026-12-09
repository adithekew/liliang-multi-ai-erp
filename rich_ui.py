"""Server-routed ERP UI. Supplier catalog is unverified; AI03/AI04 remain synthetic."""
def html_page():
    return r"""<!DOCTYPE html>
<html lang="id"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>PT. Liliang International | ERP Multi-AI</title><link rel="icon" type="image/jpeg" href="/branding/logo?v=20261020">
<style>
:root{--navy:#102546;--navy2:#1b3b63;--blue:#2864df;--mint:#12bca4;--text:#17304f;--muted:#75859b;--bg:#f4f7fc;--border:#e4ebf5;--red:#ba394d;font-family:Inter,Segoe UI,Arial,sans-serif;color:var(--text);background:var(--bg)}
*{box-sizing:border-box}body{margin:0;min-height:100vh}button,input,textarea,select{font:inherit}button{cursor:pointer}
.layout{min-height:100vh;display:flex}.sidebar{width:254px;background:var(--navy);color:#cddbf0;padding:25px 16px;position:sticky;top:0;height:100vh;flex-shrink:0;overflow:auto}.brand{display:flex;align-items:center;gap:11px;padding:7px 10px 26px;border-bottom:1px solid #ffffff1c;margin-bottom:22px}
.logo{width:42px;height:42px;background:linear-gradient(135deg,#2d86f7,#17d1b2);color:white;border-radius:14px;display:flex;align-items:center;justify-content:center;font-weight:900;font-size:21px}
.brand strong{color:white;font-size:18px}.brand small{display:block;color:#9ebbd5;font-size:10px;margin-top:3px;letter-spacing:.1em}
.menutitle{text-transform:uppercase;color:#7897b6;font-size:10px;letter-spacing:.15em;padding:16px 13px 7px;font-weight:800}
.navitem{display:flex;gap:12px;align-items:center;color:#cbd9e9;text-decoration:none;border:0;background:transparent;width:100%;text-align:left;padding:13px 12px;border-radius:10px;margin:3px 0;font-size:13px;font-weight:600}
.navitem span{font-size:18px;width:22px;text-align:center}.navitem:hover,.navitem.active{background:#27507f;color:#fff}.sidefoot{border-top:1px solid #ffffff21;margin-top:26px;padding:19px 12px;color:#9fb8d1;font-size:12px;line-height:1.6}
.main{flex:1;min-width:0}.topbar{background:#fff;border-bottom:1px solid var(--border);height:72px;display:flex;align-items:center;justify-content:space-between;padding:0 34px;gap:12px}
.topbar strong{font-size:15px}.topright{display:flex;align-items:center;gap:12px;font-size:12px}.rolepill{background:#eff4ff;color:#1c5abf;padding:7px 12px;border-radius:20px;font-weight:800}.avatar{width:35px;height:35px;background:#e4edfb;border-radius:50%;display:grid;place-items:center;font-weight:900;color:#235caf}
.content{padding:30px 35px 60px;max-width:1490px;margin:0 auto}.eyebrow{font-size:10px;text-transform:uppercase;letter-spacing:.16em;font-weight:900;color:#227bc2}
h1{font-size:28px;letter-spacing:-.03em;margin:7px 0 9px;color:var(--navy)}h2{font-size:17px;margin:0 0 14px;color:var(--navy)}h3{font-size:14px;margin:0 0 12px}.sub{color:var(--muted);font-size:13px;line-height:1.65;max-width:830px}
.hero{background:linear-gradient(112deg,#112b50,#25578e);color:white;border-radius:18px;padding:28px 32px;margin-bottom:22px;display:flex;justify-content:space-between;align-items:center;gap:20px}
.hero h1{color:#fff;margin:4px 0}.hero .sub{color:#b9d1ea}.hero .eyebrow{color:#66ebd5}.orbit{font-size:52px;color:#9feee5;opacity:.9}
.warning{border:1px solid #f7dcad;background:#fffaf0;color:#7d5923;border-radius:10px;padding:12px 16px;font-size:12px;line-height:1.6;margin-bottom:20px}
.grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:16px}.grid.two{grid-template-columns:repeat(2,minmax(0,1fr))}
.card{background:#fff;border:1px solid var(--border);border-radius:15px;padding:21px;box-shadow:0 7px 26px #2a436208;margin-bottom:16px;min-width:0}.card h2{margin-bottom:16px}.kpi{font-size:29px;font-weight:850;margin:13px 0 4px;color:var(--navy)}.kpi-lbl{font-size:12px;font-weight:800;color:#667a92}.iconbox{display:grid;place-items:center;font-size:23px;width:44px;height:44px;background:#eff5ff;border-radius:12px}
.module{border-top:4px solid #2d73d8;display:flex;flex-direction:column;min-height:246px}.module:nth-child(2){border-top-color:#13ad9f}.module:nth-child(3){border-top-color:#885bd7}.module:nth-child(4){border-top-color:#e8a144}
.module p{color:#697f97;font-size:12px;line-height:1.65;flex:1}.line{display:flex;align-items:center;justify-content:space-between;gap:8px}.status{font-weight:800;color:#3869a7;background:#eaf1fc;padding:6px 9px;border-radius:8px;font-size:10px}.small{font-size:12px;color:var(--muted)}
.btn{border:0;border-radius:9px;padding:11px 17px;background:var(--blue);color:#fff;font-size:12px;font-weight:800;display:inline-flex;align-items:center;justify-content:center;gap:7px;text-decoration:none;min-height:38px}
.btn.secondary{background:#eff4fb;color:#1e558f}.btn:disabled{opacity:.45;cursor:not-allowed}.btn:hover{filter:brightness(.95)}.btn.danger{background:#b83b4e}.actions{display:flex;align-items:center;gap:9px;flex-wrap:wrap}
label{font-size:12px;font-weight:750;color:#536883;display:block;margin:11px 0 7px}
input,select,textarea{padding:11px 13px;border:1px solid #d2deed;border-radius:9px;color:var(--navy);background:white;width:100%;font-size:13px;outline:0}
input:focus,textarea:focus,select:focus{border-color:#4189df;box-shadow:0 0 0 3px #4189df16}textarea{min-height:96px;resize:vertical}.form-actions{margin-top:15px}
.tablewrap{overflow-x:auto}table{width:100%;border-collapse:collapse;font-size:12px}th{background:#f5f8fd;color:#5d738d;font-weight:800}th,td{text-align:left;padding:12px;border-bottom:1px solid #eaf0f7;vertical-align:top}td{color:#2f4b69}td .btn{padding:7px 9px;min-height:28px}pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#f6f9fd;border-radius:10px;padding:15px;font-size:12px;line-height:1.7}
.tag{display:inline-block;font-size:10px;border-radius:7px;padding:5px 8px;font-weight:850;background:#e9f7f2;color:#187f66}.tag.unknown{background:#fff3df;color:#916316}
.toolbar{display:flex;justify-content:space-between;align-items:center;gap:10px;margin-bottom:16px;flex-wrap:wrap}
.note{color:#6f8399;font-size:11px;line-height:1.6;margin:8px 0}.empty{padding:20px;text-align:center;color:#8b9caf}.error{color:var(--red);font-size:12px}
.dialog-backdrop{position:fixed;inset:0;background:#0a183a99;z-index:70;display:grid;place-items:center;padding:18px}
.dialog-panel{background:#fff;border-radius:15px;padding:23px;width:min(520px,100%);max-height:90vh;overflow:auto;box-shadow:0 20px 70px #0004}
.dialog-panel .actions{justify-content:flex-end;margin-top:18px}
.session-alert{position:fixed;right:18px;bottom:18px;z-index:60;max-width:410px;background:#fff;padding:18px;border:2px solid #e4ab3c;border-radius:14px;box-shadow:0 10px 45px #0018}
#toast{position:fixed;bottom:25px;right:25px;background:#173858;color:white;padding:14px 22px;border-radius:10px;display:none;box-shadow:0 8px 25px #12294533;z-index:50;font-size:13px}
#loginwrap{min-height:100vh;display:flex;align-items:center;justify-content:center;padding:20px;background:linear-gradient(132deg,#122948,#2864a3)}
.login{width:min(450px,100%);padding:33px;background:#fff;border-radius:19px;box-shadow:0 25px 60px #04183244}
.login h1{font-size:24px}.login .logo{width:52px;height:52px;margin-bottom:20px}.fine{font-size:11px;color:#8193a8;line-height:1.6}
.chart{display:flex;align-items:end;gap:5px;height:175px;border-bottom:1px solid #dee8f2;margin:18px 0 12px}.bar{flex:1;min-width:9px;background:#c8daf8;border-radius:5px 5px 0 0;position:relative}.bar.pred{background:#18bda7}.bar:hover:after{content:attr(title);position:absolute;bottom:100%;left:0;background:#243c5b;color:#fff;padding:5px;border-radius:5px;white-space:nowrap;font-size:10px;z-index:3}.tabs{display:flex;gap:7px;flex-wrap:wrap;margin:18px 0}
.mobilemenu{display:none}.hide{display:none!important}@media(max-width:1150px){.grid{grid-template-columns:repeat(2,1fr)}}@media(max-width:760px){.sidebar{display:none}.sidebar.open{display:block;position:fixed;z-index:10}.mobilemenu{display:inline-block}.topbar{padding:0 15px}.content{padding:20px 14px}.grid,.grid.two{grid-template-columns:1fr}.hero{padding:22px}.orbit{display:none}.topright .rolepill{display:none}}

/* No horizontally clipped ML method cells on desktop/tablet */
.research-models{width:100%;min-width:0;table-layout:fixed}
.research-models th,.research-models td{overflow-wrap:anywhere;word-break:normal;line-height:1.5}
.research-models th:nth-child(1){width:25%}
.research-models th:nth-child(2){width:38%}
.research-models th:nth-child(3){width:25%}
.research-models th:nth-child(4){width:12%}
.research-models .tag{white-space:normal;overflow-wrap:anywhere;max-width:100%}
@media(max-width:1000px){.research-models{font-size:11px}.research-models th,.research-models td{padding:8px}}
@media(max-width:620px){.research-models{min-width:650px}}

/* Official LiLiang International logo: shared on every page */
.official-login-logo{display:block;width:min(310px,100%);height:auto;aspect-ratio:2048/550;object-fit:contain;background:#000;border-radius:8px;margin:0 0 18px}
.official-sidebar-logo{display:block;width:100%;height:auto;aspect-ratio:2048/550;object-fit:contain;background:#000;border-radius:8px}
.brand.official-brand{display:block;padding:8px 7px 20px}
.official-brand-caption{font-size:11px;letter-spacing:.08em;color:#abc8e6;margin-top:8px}
.topbar-official{display:flex;align-items:center;gap:12px;min-width:0}
.official-topbar-logo{display:block;width:116px;height:auto;aspect-ratio:2048/550;object-fit:contain;background:#000;border-radius:5px;flex-shrink:0}
@media(max-width:850px){.official-topbar-logo{width:80px}.topbar-official .fine{display:none}}
</style></head><body><div id="root"></div><div id="toast"></div><script>
const $=id=>document.getElementById(id);
const escapeHtml=(s)=>String(s===undefined||s===null?"":s).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
// Only the short-lived JWT is in tab-scoped sessionStorage. No SKU, inquiry,
// research metrics, or transaction records are stored/cached on the device.
const PAGE_URLS={
 hub:"/workspace",agent:"/ai/agent-pilot",agentadvisor:"/ai/inquiry-advisor",hybrid:"/ai/hybrid",research:"/ai/evidence",systems:"/ai/status",datareadiness:"/ai/data-readiness",learning:"/learning/center",
 overview:"/dashboard",inquiries:"/inquiries",transactions:"/transactions",catalog:"/catalog",stockreference:"/stock/reference",wms:"/wms/sandbox",
 bundling:"/sales/bundling",forecast:"/inventory/forecast",
 users:"/admin/users",roles:"/admin/roles",migration:"/admin/catalog-migration",
 audit:"/admin/audit",reports:"/reports"
};
const INITIAL_PAGE=Object.keys(PAGE_URLS).find(k=>PAGE_URLS[k]===window.location.pathname) || "hub";
let token=sessionStorage.getItem("liliang_token")||"",me=null,page=INITIAL_PAGE,capabilities=[];
try{
 const url=new URL(window.location.href);
 if(url.searchParams.has("utm_source")){
  url.searchParams.delete("utm_source");
  history.replaceState({}, "", url.pathname+url.search+url.hash);
 }
}catch(_){}

async function api(path,method="GET",body=null){
 let opt={method,cache:"no-store",credentials:"same-origin",headers:{"Content-Type":"application/json","Cache-Control":"no-store",...(token?{"Authorization":"Bearer "+token}:{})}};
 if(body!==null)opt.body=JSON.stringify(body);
 let res=await fetch(path,opt),json;
 if(res.status===401 && path!=="/v1/auth/login"){
   sessionStorage.removeItem("liliang_token");sessionStorage.removeItem("liliang_last_activity");token="";
   loginScreen("Sesi berakhir. Silakan login ulang.");throw Error("Session expired. Please login again.");
 }
 try{json=await res.json()}catch{throw Error("Server HTTP "+res.status+" did not return JSON. Check service logs and /readyz.");}
 if(!res.ok)throw Error(typeof json.detail==="string"?json.detail:JSON.stringify(json.detail||json));
 return json;
}
function actionForm(title,fields){
 return new Promise(resolve=>{
  const overlay=document.createElement("div");overlay.className="dialog-backdrop";overlay.id="actionOverlay";
  const body=fields.map(f=>{
   const id="field_"+f.name;
   const common=' id="'+id+'" name="'+f.name+'" required';
   const opts=(f.options||[]).map(o=>'<option value="'+escapeHtml(o[0])+'">'+escapeHtml(o[1])+'</option>').join("");
   const control=f.options?'<select'+common+'>'+opts+'</select>':
     f.multiline?'<textarea'+common+' minlength="'+(f.minlength||1)+'" maxlength="500"></textarea>':
     '<input'+common+' type="'+(f.type||"text")+'"'+(f.type==="number"?' min="0" step="any"':'')+(f.minlength?' minlength="'+f.minlength+'"':'')+'>';
   return '<label for="'+id+'">'+escapeHtml(f.label)+'</label>'+control;
  }).join("");
  overlay.innerHTML='<section class="dialog-panel" role="dialog" aria-modal="true" aria-label="'+escapeHtml(title)+'"><h2>'+escapeHtml(title)+'</h2><form id="actionEntry">'+body+'<div class="actions"><button type="button" class="btn secondary" id="actionCancel">Batal</button><button type="submit" class="btn">Simpan keputusan</button></div></form></section>';
  document.body.appendChild(overlay);
  const close=value=>{overlay.remove();resolve(value)};
  overlay.querySelector("#actionCancel").onclick=()=>close(null);
  overlay.querySelector("#actionEntry").onsubmit=e=>{
   e.preventDefault();close(Object.fromEntries(new FormData(e.target)));
  };
  overlay.querySelector("select,input,textarea")?.focus();
 });
}
function toast(s,error=false){const t=$("toast");t.textContent=s;t.style.background=error?"#ad3345":"#173858";t.style.display="block";setTimeout(()=>t.style.display="none",3900)}
function fail(e){toast(e.message||String(e),true)}
let lastUserActivity=Number(sessionStorage.getItem("liliang_last_activity"))||Date.now();
function recordActivity(){
 const now=Date.now(),idle=now-lastUserActivity;
 if(idle>1000){lastUserActivity=now;sessionStorage.setItem("liliang_last_activity",String(now))}
 if(idle>720000 && idle<900000 && token)api("/v1/auth/me").catch(()=>{});
}
for(const e of ["pointerdown","keydown","wheel","touchstart"])
 document.addEventListener(e,recordActivity,{passive:true});
function idleLogoutCheck(){
 const elapsed=Date.now()-lastUserActivity;
 if(token && elapsed>=900000){document.getElementById("idleNotice")?.remove();logout("Tidak ada aktivitas selama 15 menit. Silakan masuk kembali.","IDLE");return}
 let box=document.getElementById("idleNotice");
 const remaining=Math.ceil((900000-elapsed)/1000);
 if(!token||remaining>60){box?.remove();return}
 if(!box){
  box=document.createElement("aside");box.id="idleNotice";box.className="session-alert";box.setAttribute("role","alertdialog");
  box.innerHTML='<b>Sesi akan berakhir</b><p class="small">Akhiri pengisian formulir sebelum sesi berakhir. Data yang belum disimpan bisa hilang.</p><p id="idleCountdown" aria-live="polite"></p><button class="btn" id="keepSession">Tetap masuk</button>';
  document.body.appendChild(box);
  box.querySelector("#keepSession").onclick=async()=>{
   try{await api("/v1/auth/me");recordActivity();box.remove();toast("Sesi diperbarui")}catch(e){fail(e)}
  };
 }
 const counter=document.getElementById("idleCountdown");if(counter)counter.textContent="Tersisa "+remaining+" detik";
}
setInterval(idleLogoutCheck,15000);
document.addEventListener("visibilitychange",idleLogoutCheck);
setInterval(async()=>{
 // Refresh server-side last activity only while the user has recently interacted.
 // A truly idle browser never prolongs the session.
 if(token&&Date.now()-lastUserActivity<120000){
   try{await api("/v1/auth/me")}catch(_){}
 }
},180000);

async function logout(message="Anda telah keluar dari ERP.",reason="MANUAL"){
 const old=token;
 sessionStorage.removeItem("liliang_token");sessionStorage.removeItem("liliang_last_activity");
 token="";me=null;
 if(old)try{await fetch("/v1/auth/logout",{method:"POST",cache:"no-store",headers:{"Authorization":"Bearer "+old,"X-Logout-Reason":reason}})}catch(_){}
 document.getElementById("idleNotice")?.remove();
 loginScreen(message);
}
function loginScreen(message=""){
 $("root").innerHTML='<main id="loginwrap"><section class="login"><img class="official-login-logo" src="/branding/logo?v=20261020" alt="Logo resmi PT. Liliang International"><div class="eyebrow">RESEARCH PILOT / CLOUD</div><h1>ERP Multi-AI PT. Liliang</h1><p class="sub">Integrated B2B Flavor Workflow & Intelligent Decision Support</p><form id="signin"><label>Email Akun Internal</label><input type="email" name="email" required autocomplete="username" placeholder="admin@liliang.local"><label>Password</label><div style="display:flex;gap:6px"><input id="loginpassword" type="password" name="password" required autocomplete="current-password"><button type="button" id="togglePassword" class="btn secondary" aria-label="Tampilkan password">Lihat</button></div><p class="error" id="loginerror" role="alert"></p><div class="form-actions"><button id="signinSubmit" class="btn" style="width:100%">Masuk ke ERP →</button></div></form><p class="fine">Research development environment. Jangan masukkan data customer atau informasi rahasia perusahaan.</p></section></main>';
 $("loginerror").textContent=message;
 $("togglePassword").onclick=()=>{const p=$("loginpassword");p.type=p.type==="password"?"text":"password";$("togglePassword").textContent=p.type==="password"?"Lihat":"Sembunyikan"};
 $("signin").onsubmit=async e=>{
  e.preventDefault();const button=$("signinSubmit");if(button.disabled)return;
  button.disabled=true;button.textContent="Memverifikasi akun...";
  try{
   let obj=Object.fromEntries(new FormData(e.target)),a=await api("/v1/auth/login","POST",obj);
   token=a.access_token;sessionStorage.setItem("liliang_token",token);recordActivity();await enter();
  }catch(err){if($("loginerror"))$("loginerror").textContent=err.message}
  finally{if(document.contains(button)){button.disabled=false;button.textContent="Masuk ke ERP →"}}
 };
}
const menu=[
 ["hub","◈","Multi-AI Workspace","AI MODULES"],
 ["agent","✧","AI Agent Orchestrator","AI MODULES"],
 ["agentadvisor","◈","Inquiry Intelligence Advisor","AI MODULES"],
 ["hybrid","✦","Hybrid Semantic Lab","AI MODULES"],
 ["research","▤","AI Research Evidence","AI MODULES"],
 ["systems","◉","AI System Status","AI MODULES"],
 ["datareadiness","☑","AI Demo & Data Readiness","AI MODULES"],
 ["learning","▣","Learning & Adoption Center","USER ENABLEMENT"],
 ["overview","▦","Dashboard ERP","ERP OPERATIONS"],
 ["inquiries","☷","Inquiry & Matching","ERP OPERATIONS"],
 ["transactions","▤","Transaksi & Approval","ERP OPERATIONS"],
 ["catalog","◉","Product Catalog","ERP OPERATIONS"],
 ["stockreference","▦","Stok Fisik & Kemasan","ERP OPERATIONS"],
 ["bundling","♧","Sales Intelligence","APPLIED BI & INVENTORY"],
 ["forecast","▥","Forecast & Inventory","APPLIED BI & INVENTORY"],
 ["wms","▣","WMS UAT Sandbox","APPLIED BI & INVENTORY"],
 ["users","⚙","User Management","ADMIN"],
 ["roles","♙","UAT Role Accounts","ADMIN"],
 ["migration","⇄","Catalog Migration","ADMIN"],
 ["audit","≡","Audit Transactions","ADMIN"],
 ["reports","▤","Report Center & Cetak","REPORTING"]
];
function allowed(key){
 if(["users","roles","migration","audit"].includes(key))return me.role==="admin";
 if(key==="reports")return true;
 if(key==="hybrid"||key==="agent"||key==="agentadvisor")return ["admin","sales","technical","manager"].includes(me.role);
 if(key==="research"||key==="datareadiness")return ["admin","technical","manager"].includes(me.role);
 if(key==="inquiries")return ["admin","sales","technical","manager"].includes(me.role);
 if(key==="bundling")return ["admin","sales","manager"].includes(me.role);
 if(key==="forecast")return ["admin","sales","manager","gudang"].includes(me.role);
 if(key==="wms")return ["admin","manager","gudang"].includes(me.role);
 return true;
}
function frame(){
 let last="",items="";
 menu.filter(x=>allowed(x[0])).forEach(x=>{
  if(last!==x[3]){items+='<div class="menutitle">'+x[3]+'</div>';last=x[3]}
  items+='<a class="navitem '+(page===x[0]?"active":"")+'" href="'+PAGE_URLS[x[0]]+'"><span>'+x[1]+'</span>'+x[2]+'</a>';
 });
 $("root").innerHTML='<div class="layout"><aside class="sidebar" id="side"><div class="brand official-brand"><img class="official-sidebar-logo" src="/branding/logo?v=20261020" alt="PT. Liliang International"><div class="official-brand-caption">ERP · MULTI-AI</div></div>'+items+'<div class="sidefoot">◉ CLOUD RESEARCH PILOT<br>Version 0.8 · secure sessions + reports<br><span style="color:#58e3c9">● Services available</span></div></aside><div class="main"><header class="topbar"><div class="topbar-official"><button class="btn secondary mobilemenu" onclick="toggleMenu()">☰</button><img class="official-topbar-logo" src="/branding/logo?v=20261020" alt="PT. Liliang International"><div><strong>Enterprise Intelligence Platform</strong><div class="fine">B2B Flavor · Integrated Workflow & Research</div></div></div><div class="topright"><span class="rolepill">'+escapeHtml(me.role.toUpperCase())+'</span><span class="avatar">'+escapeHtml(me.name[0]||"U")+'</span><span class="fine">Idle timeout: 15 menit</span><button class="btn secondary" onclick="logout()">Keluar</button></div></header><main class="content"><div class="warning"><strong>RESEARCH PILOT — SUMBER DATA DIVERIFIKASI PER MODUL:</strong> Katalog dapat bersumber dari PDF pemasok yang diimpor Admin atau data sintetis; cek label sumber pada Product Catalog. Demo AI-03/04 menggunakan data sintetis; analitik dari order perusahaan yang terdaftar dipisahkan secara eksplisit. AI-01 NLP berbasis aturan dan matching inquiry bebas masih BM25; pretrained multilingual MiniLM 384-D + RRF <strong>SUDAH dijalankan</strong> di Hybrid Lab untuk 10 query sintetis yang diproses offline. Encoder neural online untuk inquiry bebas dan fine-tuning data perusahaan belum tersedia. LLM Groq sudah terintegrasi dalam AI Agent Orchestrator untuk kasus evaluasi terkontrol; validasi pakar masih diperlukan. <button class="btn secondary" style="margin-left:9px" onclick="navigate(\'systems\')">Lihat status AI & Database →</button></div><div id="view"></div></main></div></div>';
 // Sidebar links now trigger distinct HTTP GET pages (supports deep links & refresh).
}
function toggleMenu(){$("side").classList.toggle("open")}
async function enter(){
 try{me=await api("/v1/auth/me");let x=await api("/v1/ai/capabilities");capabilities=x.modules;page=INITIAL_PAGE;
 if(!allowed(page)){window.location.replace(PAGE_URLS.hub);return}
 frame();await show()}
 catch(e){token="";sessionStorage.removeItem("liliang_token");loginScreen("Sesi tidak valid. Silakan login kembali. "+e.message)}
}
function navigate(p){if(!allowed(p)||!PAGE_URLS[p])return;window.location.assign(PAGE_URLS[p])}
async function show(){
 try{if(page==="hub")await hub();else if(page==="hybrid")await hybridLab();else if(page==="research")await researchEvidence();else if(page==="systems")await aiSystemStatus();else if(page==="datareadiness")await aiDataReadiness();else if(page==="learning")await trainingCenter();else if(page==="overview")await overview();else if(page==="catalog")await catalog();else if(page==="wms")await wmsSandbox();else if(page==="inquiries")await inquiries();else if(page==="bundling")await bundling();else if(page==="forecast")await forecast();else if(page==="users")await users();else if(page==="roles")await uatRoles();else if(page==="migration")await migration();else if(page==="audit")await auditTrail();else if(page==="reports")await reportCenter()}catch(e){fail(e);$("view").innerHTML='<div class="card error">'+escapeHtml(e.message)+'</div>'}
}
const headline=(eyebrow,title,sub)=>'<div class="eyebrow">'+eyebrow+'</div><h1>'+title+'</h1><p class="sub">'+sub+'</p>';
async function hub(){
 let modules=capabilities.map((x,i)=>'<article class="card module"><div class="line"><div class="iconbox">'+["✦","◎","♧","▥"][i]+'</div><span class="status">'+escapeHtml(x.status)+'</span></div><h2 style="margin:16px 0 3px">'+escapeHtml(x.id)+' · '+escapeHtml(x.title)+'</h2><p>'+escapeHtml(x.method)+'<br><strong>Data:</strong> '+escapeHtml(x.dataset)+'</p><button class="btn secondary" onclick="'+(["demoRequirement()","demoMatch()","navigate('bundling')","navigate('forecast')"][i])+'">Lihat & Uji Modul →</button></article>').join("");
 $("view").innerHTML='<div class="hero"><div><div class="eyebrow">MULTI-AI INTEGRATION</div><h1>AI-Powered Flavor ERP</h1><p class="sub">Empat kapabilitas dalam satu platform dengan validasi Technical dan human-in-the-loop. Belum termasuk model penelitian yang telah diuji.</p><button class="btn" onclick="navigate(\'inquiries\')">Buat Customer Inquiry →</button></div><div class="orbit">✧ ◈ ✧</div></div><div class="toolbar"><h2>Multi-AI Research Modules</h2><span class="tag unknown">4 RESEARCH MODULES · 0 VALIDATED MODELS</span></div><div class="grid">'+modules+'</div><div id="lab"></div><div class="grid two"><div class="card"><h2>Research Focus (Primary)</h2><p class="sub">Inquiry → requirement NLP → BM25 + offline neural demo → RRF → UNKNOWN/provenance → Technical expert review; arbitrary live neural inference remains pending.</p><span class="tag unknown">Offline fixed-query neural proof-of-concept</span><p><button class="btn secondary" onclick="navigate(\'hybrid\')">Buka Hybrid Research Lab →</button></p></div><div class="card"><h2>Enterprise Roadmap (Secondary)</h2><p class="sub">Order basket analysis dan SKU-week forecasting memakai data simulasi. Validitas pada data perusahaan membutuhkan izin, kualitas historis penjualan, dan evaluasi terpisah.</p><span class="tag">No auto-sell / auto-restock</span></div></div>';
}
const sample="Customer membutuhkan rasa stroberi manis untuk minuman susu, halal dan cocok untuk produk dairy.";
async function demoRequirement(){
 $("lab").innerHTML='<section class="card"><div class="eyebrow">AI-01 / RULE-BASED NLP</div><h2>Requirement Interpreter Lab</h2><p class="sub">Ekstraksi profil dan aplikasi dari permintaan pelanggan bilingual. Status yang tidak dapat dibuktikan tetap UNKNOWN.</p><textarea id="query">'+escapeHtml(sample)+'</textarea><div class="actions"><button class="btn" onclick="runRequirement()">Analisis Inquiry</button><button class="btn secondary" onclick="demoMatch()">Lanjut ke AI-02 →</button></div><div id="labresult"></div></section>';
 $("lab").scrollIntoView({behavior:"smooth",block:"center"});
}
async function runRequirement(){
 try{const x=await api("/v1/ai/requirements","POST",{text:$("query").value});
 $("labresult").innerHTML='<div class="grid two" style="margin-top:18px"><div class="card"><h3>Structured Attributes</h3><p><b>Flavor:</b> '+escapeHtml(x.flavor||"UNKNOWN")+'</p><p><b>Application:</b> '+escapeHtml(x.application||"UNKNOWN")+'</p><p><b>Method:</b> '+escapeHtml(x.method)+'</p></div><div class="card"><h3>Evidence & Guardrails</h3>'+Object.entries(x.attributes).map(([name,a])=>'<p class="small">'+escapeHtml(name)+': <span class="tag '+(a.status==="UNKNOWN"?"unknown":"")+'">'+escapeHtml(a.status)+'</span></p>').join("")+'</div></div>';
 }catch(e){fail(e)}
}
async function demoMatch(){
 $("lab").innerHTML='<section class="card"><div class="eyebrow">AI-02 / BM25 RETRIEVAL</div><h2>Flavor Product Matching Lab</h2><p class="sub">Peringkat kandidat melalui BM25 lexical retrieval, bukan pretrained neural embeddings. Shortlist belum boleh dikirim ke customer sebelum validasi Technical.</p><textarea id="query">'+escapeHtml(sample)+'</textarea><div class="actions"><button class="btn" onclick="runMatch()">Cari Top-5 Flavor</button><button class="btn secondary" onclick="navigate(\'inquiries\')">Simpan ke Workflow →</button></div><div id="labresult"></div></section>';
 $("lab").scrollIntoView({behavior:"smooth",block:"center"});
}
async function runMatch(){
 try{let d=await api("/v1/ai/match-preview","POST",{text:$("query").value});
 $("labresult").innerHTML='<div class="card" style="margin-top:18px"><div class="toolbar"><h3>Candidate Top-5</h3><span class="tag unknown">Not expert validated</span></div><div class="tablewrap"><table><tr><th>Rank</th><th>SKU</th><th>Flavor Product</th><th>BM25 Score</th><th>Evidence</th><th>Constraint</th></tr>'+d.candidates.map(x=>'<tr><td>#'+x.rank+'</td><td>'+escapeHtml(x.sku)+'</td><td><b>'+escapeHtml(x.name)+'</b></td><td>'+x.score+'</td><td><div class="small">'+escapeHtml(x.explanation?.matched_terms?.join(", ")||"no lexical match")+'</div><span class="tag unknown">Not verified</span></td><td>Regulatory / Halal UNKNOWN</td></tr>').join("")+'</table></div><p class="note">Istilah yang ditampilkan merupakan jejak kecocokan leksikal, bukan bukti kelayakan teknis. Skor BM25 bukan probabilitas. Untuk menyimpan ranking, buat Inquiry dan kirim ke Technical Review.</p></div>';
 }catch(e){fail(e)}
}
async function overview(){
 let [s,c]=await Promise.all([api("/v1/analytics/summary"),api("/v1/ai/capabilities")]);
 $("view").innerHTML=headline("ERP / MANAGEMENT","Dashboard Operasional","Ringkasan workflow ERP dan kesiapan modul analitik.")+
 '<div class="grid"><div class="card"><div class="kpi-lbl">Master Flavor (Catalog)</div><div class="kpi">'+s.product_count+'</div><span class="tag unknown">'+escapeHtml(s.catalog_source||"SOURCE UNKNOWN")+'</span></div><div class="card"><div class="kpi-lbl">Customer Inquiries</div><div class="kpi">'+s.inquiry_count+'</div><span class="small">Pilot records</span></div><div class="card"><div class="kpi-lbl">Online User Accounts</div><div class="kpi">'+s.user_count+'</div><span class="small">Five-role UAT users</span></div><div class="card"><div class="kpi-lbl">Audit Events</div><div class="kpi">'+s.audit_event_count+'</div><span class="small">Transactional audit trace</span></div></div>'+
 '<div class="grid"><div class="card"><div class="kpi-lbl">Stock UNKNOWN</div><div class="kpi">'+s.stock_unknown_count+'</div><span class="small">No real stock figures imported</span></div><div class="card"><div class="kpi-lbl">Research Expert Reviews</div><div class="kpi">'+s.expert_review_count+'</div><span class="small">UAT excluded; UAT technical reviews: '+(s.uat_review_count||0)+'. Neither is model accuracy.</span></div><div class="card"><div class="kpi-lbl">AI Modules</div><div class="kpi">'+c.modules.length+'</div><span class="tag unknown">Baselines & synthetic demos</span></div><div class="card"><div class="kpi-lbl">Validated AI Models</div><div class="kpi">0</div><span class="small">Research pending</span></div></div>'+
 '<div class="grid two"><div class="card"><h2>Workflow Proyek</h2><p class="sub">Sales Inquiry → BM25 shortlist → Technical review → Manager approval. Setiap keputusan penting memerlukan persetujuan manusia.</p>'+(me.role==="gudang"?'<span class="tag unknown">Inquiry hanya untuk Sales, Technical, dan Manager.</span>':'<button class="btn" onclick="navigate(\'inquiries\')">Buka Workflow</button>')+'</div><div class="card"><h2>Integrasi Empat Modul</h2><p class="sub">AI-01 requirements, AI-02 product matching, AI-03 bundling, AI-04 demand forecasting. Pilih modul dari Multi-AI Workspace.</p><button class="btn secondary" onclick="navigate(\'hub\')">Buka Multi-AI →</button></div></div>';
}
let catalogPage=1,catalogQuery="";
async function catalog(){
 let data=await api("/v1/catalog/products?q="+encodeURIComponent(catalogQuery)+"&page="+catalogPage+"&size=50");
 const editable=["admin","gudang"].includes(me.role) && !String(me.email||"").toLowerCase().startsWith("uat-");
 $("view").innerHTML=headline("ERP / MASTER DATA","Product Flavor Catalog",
 "1.452 SKU dari katalog PDF; stok fisik telah dikonfirmasi oleh pengguna 6 Nov 2026, dengan Powder 300 g/unit, Paste 200 ml/botol, Liquid 500 ml/dirigen. Tipe lain menunggu aturan satuan. Technical validation produk tetap terpisah.")+
 '<div class="card"><div class="toolbar"><h2>Product Master · '+data.total+' SKU</h2><div class="actions"><button class="btn secondary" onclick="downloadReport(\'/v1/reports/catalog?limit=2000\',\'pdf\')">PDF 1.452 SKU</button><button class="btn secondary" onclick="downloadReport(\'/v1/reports/catalog?limit=2000\',\'csv\')">CSV Semua SKU</button><span class="tag unknown">SUPPLIER CATALOG — UNVERIFIED</span></div></div>'+
 '<div class="actions"><input id="catalogsearch" style="max-width:320px" value="'+escapeHtml(catalogQuery)+'" placeholder="Cari SKU, nama, pemakaian"><button class="btn" id="catalogfind">Cari</button><button class="btn secondary" id="catalogclear">Reset Filter</button></div>'+
 '<div class="tablewrap" style="margin-top:16px"><table><tr><th>SKU</th><th>Product Name</th><th>Type</th><th>Applications</th><th>Catalog % Text</th><th>Stok (Kemasan)</th><th>Satuan</th><th>Isi per Kemasan</th><th>Source</th>'+(editable?'<th>Inventory Action</th>':'')+'</tr>'+
 data.items.map(x=>'<tr><td><b>'+escapeHtml(x.sku)+'</b></td><td>'+escapeHtml(x.name)+'</td><td>'+escapeHtml(x.product_type||"UNKNOWN")+'</td><td>'+escapeHtml(x.application||"UNKNOWN")+'</td><td>'+escapeHtml(x.composition_raw||"NOT PROVIDED")+'</td><td>'+escapeHtml(x.stock===null?"UNKNOWN":x.stock)+'</td><td>'+escapeHtml(x.package_uom||"UNSPECIFIED")+'</td><td>'+escapeHtml(x.package_content===null?"BELUM ADA":x.package_content+" "+x.content_uom)+'</td><td><span class="tag unknown">'+escapeHtml(x.source_ref||"UNKNOWN")+'</span></td>'+(editable?'<td><button class="btn secondary" onclick="editStock('+x.id+')">Update Stock</button></td>':'')+'</tr>').join("")+
 '</table></div><div class="actions" style="margin-top:18px"><button class="btn secondary" id="prevcatalog" '+(catalogPage===1?"disabled":"")+'>← Sebelumnya</button><span class="small">Halaman '+catalogPage+' dari '+Math.max(1,Math.ceil(data.total/50))+'</span><button class="btn secondary" id="nextcatalog" '+(catalogPage*50>=data.total?"disabled":"")+'>Selanjutnya →</button></div></div>';
 $("catalogfind").onclick=()=>{catalogQuery=$("catalogsearch").value;catalogPage=1;catalog()};
 $("catalogsearch").onkeydown=e=>{if(e.key==="Enter"){catalogQuery=e.target.value;catalogPage=1;catalog()}};
 $("catalogclear").onclick=()=>{catalogQuery="";catalogPage=1;catalog()};
 $("prevcatalog").onclick=()=>{catalogPage=Math.max(1,catalogPage-1);catalog()};
 $("nextcatalog").onclick=()=>{catalogPage++;catalog()};
}
async function editStock(id){
 if(!["admin","gudang"].includes(me.role))return;
 if(String(me.email||"").toLowerCase().startsWith("uat-")){toast("Akun UAT tidak boleh mengubah stok riil.",true);return}
 const d=await actionForm("Verifikasi stok fisik SKU #"+id,[
  {name:"stock_qty",label:"Kuantitas hasil stock opname (bukan simulasi)",type:"number"},
  {name:"verification_ref",label:"Nomor dokumen hasil hitung fisik (contoh: SO-2026-001)"},
  {name:"physical_count_date",label:"Tanggal pemeriksaan stok fisik (YYYY-MM-DD)",type:"date"}
 ]);
 if(!d)return;
 const amount=Number(d.stock_qty);
 if(!Number.isFinite(amount)||amount<0){toast("Kuantitas stok tidak valid",true);return}
 if(!d.verification_ref||d.verification_ref.trim().length<6||!d.physical_count_date){
   toast("Referensi dokumen dan tanggal verifikasi stok wajib diisi",true);return
 }
 if(!confirm("Simpan stok fisik "+amount+" dengan bukti "+d.verification_ref+"? Data ini bukan UAT dan akan mengubah saldo katalog."))return;
 try{await api("/v1/products/"+id+"/stock","PATCH",{stock_qty:amount,
    verification_ref:d.verification_ref.trim(),physical_count_date:d.physical_count_date});
    toast("Stok fisik dan bukti deklarasi tercatat dalam audit");await catalog()}
 catch(err){fail(err)}
}
async function inquiries(){
 const rows=await api("/v1/inquiries");
 const canNew=["admin","sales"].includes(me.role);
 const create=canNew?'<div class="card"><h2>New Customer Inquiry</h2><form id="newinq"><label>Customer Reference (Anonymous)</label><input name="customer_ref" value="UAT-ANON" maxlength="80"><label>Deskripsi Kebutuhan Flavor</label><textarea name="requirement" minlength="5" required placeholder="Contoh: Butuh mango flavor untuk minuman."></textarea><label>Bentuk produk yang diminta pelanggan</label><select name="requested_form"><option value="">Belum ditentukan — minta konfirmasi pelanggan</option><option value="powder">Powder / serbuk</option><option value="liquid">Liquid / cair</option><option value="paste">Paste / pasta</option><option value="oil">Oil / minyak</option><option value="emulsion">Emulsion / emulsi</option></select><p class="note">Aplikasi minuman TIDAK selalu berarti bentuk cair; serbuk juga bisa relevan. Pilih bentuk hanya jika sudah dikonfirmasi oleh pelanggan.</p><div class="form-actions"><button class="btn">Simpan Inquiry</button></div></form></div>':"";
 const tableRows=rows.map(x=>{
  const actions=[];
  if(x.status==="RETURNED"&&["sales","admin"].includes(me.role))
   actions.push('<button class="btn secondary" onclick="reviseInquiry('+x.id+')">Revisi & Ajukan Ulang</button>');
  if(x.status==="RETURNED"&&["sales","admin","technical","manager"].includes(me.role))
   actions.push('<button class="btn secondary" onclick="showManagerFeedback('+x.id+')">Lihat Alasan RETURN</button>');
  if(x.status==="NEW"&&["sales","admin"].includes(me.role))
   actions.push('<button class="btn secondary" onclick="matchInquiry('+x.id+')">Run BM25 Matching</button>');
  if(x.status!=="NEW"&&["sales","admin","technical","manager"].includes(me.role))
   actions.push('<button class="btn secondary" onclick="viewLatestMatch('+x.id+')">View Candidates</button>');
  if(x.status==="TECH_REVIEWED"&&["admin","manager"].includes(me.role))
   actions.push('<button class="btn secondary" onclick="managerApproval('+x.id+')">Approval / Return</button>');
  if(["admin","sales","technical","manager"].includes(me.role))
   actions.push('<button class="btn secondary" onclick="printReport(\'/v1/reports/inquiry/'+x.id+'\')">Cetak PDF</button>');
  return '<tr><td>#'+x.id+'</td><td>'+escapeHtml(x.customer_ref||"Restricted")+'</td><td>'+escapeHtml(x.requirement||"Restricted")+'</td><td><span class="tag">'+escapeHtml(x.status)+'</span></td><td>'+actions.join(" ")+'</td></tr>';
 }).join("");
 $("view").innerHTML=headline("ERP / SALES TO TECHNICAL","Inquiry & Matching Workflow",
 "Sales membuat inquiry dan menjalankan matching satu kali; Technical melihat kandidat run yang sama; Manager meninjau keputusan Technical. Gudang hanya mengelola stok.")+
 '<div class="grid two"><div>'+create+'</div><div class="card"><h2>Human-in-the-Loop</h2><p class="sub">1. Sales memasukkan requirement dan menjalankan BM25 Top-5.<br>2. Technical membuka kandidat yang tersimpan lalu memberi relevansi 0–3.<br>3. Manager melihat review dan menyetujui hanya jika ada ACCEPT.<br>4. Gudang memperbarui stok jika jumlahnya sudah terverifikasi.</p><span class="tag unknown">No automatic sales</span></div></div>'+
 '<div class="card"><div class="toolbar"><h2>Inquiry Register</h2><button type="button" class="btn secondary" onclick="inquiries()">Perbarui daftar</button></div><div class="tablewrap"><table><tr><th>ID</th><th>Customer</th><th>Requirement</th><th>Status</th><th>Action</th></tr>'+tableRows+'</table></div>'+(!rows.length?'<p class="empty">Belum ada inquiry baru. Gunakan contoh anonim untuk UAT, bukan data pelanggan nyata.</p>':'')+'</div><div id="workflowResult"></div>';
 if(canNew)$("newinq").onsubmit=async e=>{e.preventDefault();try{
  const z=Object.fromEntries(new FormData(e.target));
  const form=z.requested_form;delete z.requested_form;
  if(form)z.requirement+="; bentuk produk yang dikonfirmasi: "+form;
  const button=e.target.querySelector('button[type="submit"],.form-actions button');
  if(button.disabled)return;button.disabled=true;
  try{await api("/v1/inquiries","POST",z);toast("Inquiry disimpan");await inquiries()}
  finally{if(document.contains(button))button.disabled=false}
 }catch(err){fail(err)}};
}
async function showManagerFeedback(id){
 try{
  const x=await api("/v1/inquiries/"+id+"/manager-feedback");
  const feedback=x.last_manager_decision;
  const msg=feedback?(feedback.reason||"Alasan tidak tercatat pada riwayat lama."):"Belum ada keputusan Manager.";
  const holder=$("workflowResult");
  holder.innerHTML='<div class="card"><h2>Manager Feedback — Inquiry #'+id+'</h2>'+
    '<p class="note">Keputusan terakhir: '+escapeHtml(feedback?.action||"NONE")+'</p>'+
    '<p>'+escapeHtml(msg)+'</p></div>';
 }catch(e){fail(e)}
}
async function reviseInquiry(id){
 if(!["admin","sales"].includes(me.role))return;
 try{
  const x=await api("/v1/inquiries/"+id+"/manager-feedback");
  const feedback=x.last_manager_decision;
  const original=(await api("/v1/inquiries")).find(i=>i.id===id);
  if(!original){toast("Inquiry tidak ditemukan pada daftar milik Anda",true);return}
  const answer=await actionForm("Revisi Inquiry #"+id+" — "+(feedback?.reason||"Alasan RETURN lama tidak tercatat"),[
   {name:"requirement",label:"Requirement hasil klarifikasi (ubah substansi, 5–500 karakter)",multiline:true,minlength:5}
  ]);
  if(!answer)return;
  if(answer.requirement.trim()===(original.requirement||"").trim()){
    toast("Requirement revisi harus berbeda dari sebelumnya",true);return
  }
  await api("/v1/inquiries/"+id+"/revise","POST",{requirement:answer.requirement});
  toast("Revisi disimpan. Jalankan BM25 baru, lalu review ulang oleh Technical.");
  await inquiries();
 }catch(e){fail(e)}
}
function renderInquiryInsight(d){
 const i=d.insight;
 if(!i)return '';
 const safe=v=>escapeHtml(String(v===undefined||v===null?"—":v));
 const req=i.interpreted_requirement||{};
 const val=x=>Array.isArray(x)&&x.length?x.join(", "):"Belum ditentukan";
 const indicators=(i.candidates||[]).map((x,j)=>{
  const flags=x.flags.map(f=>'<li><b>'+safe(f.aspect)+'</b> · <span class="tag '+(f.status==="MISMATCH"?"unknown":"")+'">'+safe(f.status)+'</span> '+safe(f.detail)+'</li>').join("");
  return '<details style="padding:12px 0;border-top:1px solid #e4ebf5" '+(j===0?'open':'')+'>'+
   '<summary style="cursor:pointer;font-weight:700">'+safe(x.sku)+' · '+safe(x.decision_support)+(x.risk==="HIGH"?' · PERINGATAN':'')+'</summary>'+
   '<p class="small">'+safe(x.note)+'</p><ul class="small">'+flags+'</ul>'+
   '<p class="fine">Sumber: '+safe(x.catalog_source)+' · Status evidence: '+safe(x.evidence_classification)+
   ' · Keputusan Technical: '+safe(x.technical_decision||"PENDING")+'</p>'+
   (x.technical_note?'<p class="small"><b>Catatan Technical:</b> '+safe(x.technical_note)+'</p>':'')+'</details>';
 }).join('');
 const tasks=i.next_actions.map(x=>'<li>'+safe(x)+'</li>').join("");
 return '<section class="card" style="border-left:4px solid #2f6cbd">'+
 '<div class="toolbar"><h2>Inquiry Insight & Catatan Keputusan</h2><span class="tag unknown">ANALISIS KATALOG · BUKAN VALIDASI PAKAR</span></div>'+
 '<p class="sub">'+safe(i.summary)+'</p>'+
 '<div class="grid"><div class="card"><span class="fine">Rasa terdeteksi</span><h3>'+safe(val(req.flavors))+'</h3></div>'+
 '<div class="card"><span class="fine">Bentuk dibutuhkan</span><h3>'+safe(val(req.forms))+'</h3></div>'+
 '<div class="card"><span class="fine">Aplikasi</span><h3>'+safe(val(req.applications))+'</h3></div></div>'+
 '<p class="small"><b>Tahap saat ini:</b> '+safe(i.stage)+' · <b>Ranking sumber:</b> '+safe(i.ranking_method)+'</p>'+
 '<h3>Insight per SKU / alasan dan risiko</h3>'+indicators+
 '<h3 style="margin-top:16px">Tindak lanjut per role</h3><ol class="small">'+tasks+'</ol>'+
 '<p class="note">'+safe(i.notice)+'</p></section>';
}
function displayCandidates(d){
 const run=d.run_id||null;
 if(!run){$("workflowResult").innerHTML=renderInquiryInsight(d)+'<div class="card"><p class="empty">Belum ada matching untuk inquiry ini.</p></div>';return}
 if(!d.candidates||!d.candidates.length){
   $("workflowResult").innerHTML=renderInquiryInsight(d)+'<div class="card"><h2>NO MATCH — Perlu Klarifikasi</h2><p class="error">Sistem tidak menemukan SKU yang memenuhi rasa atau bentuk produk yang diminta. Tidak ada substitusi otomatis.</p><p class="note">Periksa ejaan, tipe produk dan spesifikasi; buat inquiry baru setelah kebutuhan diperjelas. Tidak ada keputusan Technical/Manager tanpa kandidat yang dapat diverifikasi.</p></div>';
   return;
 }
 $("workflowResult").innerHTML=renderInquiryInsight(d)+'<div class="card"><div class="toolbar"><h2>Saved Matching Run #'+run+'</h2><span class="tag unknown">'+escapeHtml(d.method||"BM25")+'</span></div><p class="sub">'+escapeHtml(d.notice||"Technical review required. BM25 score is not accuracy.")+'</p><div class="tablewrap"><table><tr><th>Rank</th><th>SKU</th><th>Flavor</th><th>Bentuk Katalog</th><th>BM25 Score</th><th>Expert Review</th><th>Action</th></tr>'+
 d.candidates.map(x=>{
  const label=x.expert_decision?escapeHtml(x.expert_decision)+" / relevance "+escapeHtml(x.expert_relevance):"PENDING";
  const conflict=x.historical_review_conflict===true;
  const form=escapeHtml(x.product_form||"UNKNOWN");
  const control=(me.role==="technical"&&!x.expert_decision && d.status!=="APPROVED"&&d.status!=="RETURNED")?'<button class="btn secondary" onclick="expertReview('+run+','+x.product_id+')">Review 0–3</button>':"—";
  return '<tr><td>#'+x.rank+'</td><td>'+escapeHtml(x.sku)+'</td><td>'+escapeHtml(x.name)+'</td><td><span class="tag '+(form==="UNKNOWN"?"unknown":"")+'">'+form+'</span></td><td>'+x.score+'</td><td><span class="tag '+(conflict?"unknown":"")+'">'+label+'</span>'+(conflict?'<p class="error">HISTORICAL UAT CONFLICT — needs re-review; never use as research label</p>':"")+'</td><td>'+control+'</td></tr>';
 }).join("")+'</table></div><p class="note">Bentuk produk yang tidak disebut pelanggan harus dikonfirmasi oleh Sales/Technical. Powder tidak otomatis salah untuk beverage; rekomendasi belum membuktikan kesesuaian aplikasi. All stock, halal and regulatory suitability remain UNKNOWN without verified evidence. Scores are not probabilities. Review UAT historis yang konflik ditandai dan tidak diperbaiki diam-diam.</p></div>';
 $("workflowResult").scrollIntoView({behavior:"smooth",block:"start"});
}
const matchingInFlight=new Set();
async function matchInquiry(id){
 if(matchingInFlight.has(id))return;matchingInFlight.add(id);
 document.querySelectorAll('button[onclick="matchInquiry('+id+')"]').forEach(b=>{b.disabled=true;b.textContent="Memproses Matching..."});
 try{
  const d=await api("/v1/inquiries/"+id+"/match","POST");
  await inquiries();
  displayCandidates(d);
 }catch(e){
  if(String(e.message||"").includes("409")||/already (matched|processed)/i.test(String(e.message||""))){
    await inquiries();await viewLatestMatch(id);return;
  }
  fail(e);
 }finally{matchingInFlight.delete(id)}
}
async function viewLatestMatch(id){
 try{
  const d=await api("/v1/inquiries/"+id+"/latest-match");
  displayCandidates(d);
 }catch(e){fail(e)}
}
async function expertReview(run,product){
 if(me.role!=="technical")return;
 const d=await actionForm("Technical Review — SKU #"+product,[
  {name:"decision",label:"Keputusan",options:[["NEEDS_INFO","NEEDS_INFO — perlu bukti tambahan"],["REJECT","REJECT — tidak sesuai"],["ACCEPT","ACCEPT — terverifikasi relevan"]]},
  {name:"relevance_label",label:"Relevansi 0–3 (hanya 3 boleh ACCEPT)",options:[["0","0 — tidak terkait"],["1","1 — kategori mirip"],["2","2 — relevan dengan catatan"],["3","3 — relevansi tinggi"]]},
  {name:"rationale",label:"Alasan Technical (≥5 karakter)",multiline:true,minlength:5}
 ]);
 if(!d)return;
 if((d.decision==="ACCEPT"&&d.relevance_label!=="3")||(d.relevance_label==="0"&&d.decision!=="REJECT")){
  toast("Gunakan NEEDS_INFO untuk label 2. ACCEPT hanya boleh label 3; label 0 wajib REJECT.",true);return
 }
 try{await api("/v1/matches/"+run+"/review","POST",{product_id:product,decision:d.decision,relevance_label:Number(d.relevance_label),rationale:d.rationale});toast("Technical review tersimpan");await inquiries()}catch(e){fail(e)}
}
async function managerApproval(id){
 if(!["manager","admin"].includes(me.role))return;
 const d=await actionForm("Manager — Keputusan Inquiry #"+id,[
  {name:"decision",label:"Keputusan",options:[["APPROVE","APPROVE — setujui"],["RETURN","RETURN — kembalikan ke Sales"]]},
  {name:"note",label:"Alasan persetujuan / pengembalian (≥5 karakter)",multiline:true,minlength:5}
 ]);
 if(!d)return;
 try{let r=await api("/v1/inquiries/"+id+"/decision","POST",d);toast("Status: "+r.status);await inquiries()}catch(e){fail(e)}
}
async function wmsSandbox(){
 const data=await api("/v1/wms/demo");
 const editable=["admin","gudang"].includes(me.role);
 const summary=data.skus.map(x=>'<div class="card"><div class="kpi-lbl">'+escapeHtml(x.sku)+'</div>'+
  '<div class="kpi">'+escapeHtml(x.virtual_on_hand_kg)+' kg</div><p class="note">'+escapeHtml(x.name)+'</p></div>').join("");
 const rows=data.movements.map(x=>'<tr><td>'+escapeHtml(x.id)+'</td><td>'+escapeHtml(x.reference)+'</td>'+
 '<td>'+escapeHtml(x.sku)+'</td><td>'+escapeHtml(x.movement)+'</td>'+
 '<td>'+escapeHtml(x.qty_kg)+'</td><td>'+escapeHtml(x.note)+'</td><td>'+escapeHtml(x.at)+'</td></tr>').join("");
 const entry=editable?'<div class="card"><h2>Input Simulasi Gudang (bukan stok perusahaan)</h2><form id="wmsUatForm">'+
 '<label>Nomor referensi unik UAT-*</label><input name="reference" required minlength="8" maxlength="70" placeholder="UAT-WMS-00001">'+
 '<label>SKU virtual</label><select name="sku" required>'+
 data.skus.map(x=>'<option value="'+escapeHtml(x.sku)+'">'+escapeHtml(x.sku)+'</option>').join("")+'</select>'+
 '<label>Jenis transaksi</label><select name="movement" required><option value="IN">IN / Penerimaan</option><option value="OUT">OUT / Pengeluaran</option></select>'+
 '<label>Kuantitas (KG)</label><input name="qty_kg" type="number" step="0.001" min="0.001" max="100000" required>'+
 '<label>Catatan simulasi</label><textarea name="note" minlength="5" maxlength="180" required placeholder="Barang contoh UAT, bukan penerimaan sebenarnya"></textarea>'+
 '<div class="actions"><button type="submit" class="btn">Catat UAT WMS</button></div></form></div>':"";
 $("view").innerHTML=headline("WMS / DEMO ISOLATED","Gudang: Penerimaan, Pengeluaran & Ledger",
   "Hanya transaksi simulasi UAT dengan tiga SKU fiktif. Tidak menggunakan atau mengubah stok 1.452 SKU perusahaan.")+
 '<div class="warning"><b>UAT SANDBOX ONLY:</b> saldo pada halaman ini bukan stok fisik, bukan WMS produksi, dan tidak terhubung dengan Sales Order maupun invoice. Barang OUT harus memiliki saldo simulasi cukup. Semua referensi UAT harus unik.</div>'+
 '<div class="grid">'+summary+'</div>'+entry+
 '<div class="card"><div class="toolbar"><h2>Riwayat IN / OUT Virtual</h2>'+
 '<button type="button" class="btn secondary" onclick="wmsSandbox()">Refresh</button>'+
 '<button type="button" class="btn secondary" onclick="downloadReport(\'/v1/reports/wms_demo\',\'pdf\')">Laporan WMS UAT PDF</button></div>'+
 '<div class="tablewrap"><table><tr><th>ID</th><th>Referensi</th><th>SKU UAT</th><th>IN/OUT</th><th>Qty KG</th><th>Catatan UAT</th><th>Waktu UTC</th></tr>'+rows+'</table></div>'+
 (rows?"":'<p class="note">Belum ada transaksi sandbox. Sebagai Gudang, masukkan transaksi IN dahulu lalu OUT.</p>')+'</div>';
 if(editable){
  $("wmsUatForm").onsubmit=async e=>{
   e.preventDefault();
   const btn=e.target.querySelector('button[type="submit"]');if(btn.disabled)return;
   btn.disabled=true;
   try{
    const data=Object.fromEntries(new FormData(e.target));
    data.qty_kg=Number(data.qty_kg);
    const saved=await api("/v1/wms/demo/movements","POST",data);
    toast("Transaksi WMS UAT tersimpan; saldo virtual "+saved.balance_kg+" KG");
    await wmsSandbox();
   }catch(err){fail(err)}finally{if(document.contains(btn))btn.disabled=false}
  };
 }
}
async function bundling(){
 let d=await api("/v1/ai/bundling");
 $("view").innerHTML=headline("AI-03 / SALES INTELLIGENCE","Product Bundling Insights","Analisis ko-pembelian memakai association rules dari 16 keranjang transaksi sintetis. Tidak ada histori PT. Liliang yang digunakan.")+
 '<div class="grid"><div class="card"><div class="kpi-lbl">Synthetic Baskets</div><div class="kpi">'+d.basket_count+'</div></div><div class="card"><div class="kpi-lbl">Candidate Rules</div><div class="kpi">'+d.rules.length+'</div></div><div class="card"><div class="kpi-lbl">Auto-Sell</div><div class="kpi">OFF</div></div><div class="card"><div class="kpi-lbl">Data Source</div><div class="kpi" style="font-size:20px">DEMO</div></div></div>'+
 '<div class="card"><div class="actions"><button class="btn secondary" onclick="downloadReport(\'/v1/reports/ai_bundling\',\'pdf\')">Report PDF</button><button class="btn secondary" onclick="printReport(\'/v1/reports/ai_bundling\')">Cetak</button></div><h2>Frequently Bought Together · Association Rules</h2><div class="tablewrap"><table><tr><th>When customer buys</th><th>Also bought</th><th>Count</th><th>Support</th><th>Confidence</th><th>Lift</th></tr>'+d.rules.map(x=>'<tr><td><b>'+escapeHtml(x.antecedent_sku)+'</b></td><td>'+escapeHtml(x.recommended_sku)+'</td><td>'+x.co_occurrences+'</td><td>'+(x.support*100).toFixed(1)+'%</td><td>'+(x.confidence*100).toFixed(1)+'%</td><td><span class="tag">'+x.lift.toFixed(2)+'×</span></td></tr>').join("")+'</table></div><p class="note">Threshold: support ≥12%, confidence ≥35%. Semua nilai diturunkan dari keranjang buatan; evaluasi pada histori transaksi aktual diperlukan.</p></div>'+
 '<div class="grid two"><div class="card"><h2>Bagaimana AI-03 bekerja?</h2><p class="sub">Order baskets → frequency counts → association rules → business filters → validasi Sales. Untuk data aktual, batal/retur, promosi dan split temporal harus diproses.</p></div><div class="card"><h2>Research Scope</h2><p class="sub">AI-03 merupakan eksperimen sekunder. Angka lift pada demo tidak dapat diklaim sebagai pola pembelian PT. Liliang.</p></div></div>';
}
async function forecast(){
 const allowed=[
  {sku:"FLV-STRAW-01",name:"Strawberry (Synthetic)"},
  {sku:"FLV-VANI-02",name:"Vanilla (Synthetic)"},
  {sku:"FLV-MANG-03",name:"Mango (Synthetic)"},
  {sku:"FLV-CHOCO-04",name:"Chocolate (Synthetic)"},
  {sku:"FLV-LEMON-05",name:"Lemon (Synthetic)"}
 ];
 $("view").innerHTML=headline("AI-04 / DEMAND FORECASTING","Sales Demand Intelligence","Forecast ini menggunakan SKU dan transaksi SINTETIS tersendiri, bukan katalog PDF maupun riwayat penjualan PT. Li Liang. Baseline 4-week moving average.")+
 '<div class="card"><div class="actions"><button class="btn secondary" onclick="downloadReport(\'/v1/reports/ai_forecast\',\'pdf\')">Report PDF Forecast (Synthetic)</button><button class="btn secondary" onclick="printReport(\'/v1/reports/ai_forecast\')">Cetak</button></div><div class="grid two"><div><label>Forecast SKU</label><select id="sku">'+allowed.map(x=>'<option value="'+escapeHtml(x.sku)+'">'+escapeHtml(x.sku)+' — '+escapeHtml(x.name)+'</option>').join("")+'</select></div><div><label>Prediction Horizon</label><select id="horizon"><option value="4">4 minggu</option><option value="8">8 minggu</option></select></div></div><div class="form-actions"><button class="btn" onclick="runForecast()">Jalankan Forecast →</button></div></div><div id="forecastResult"></div>';
 if(["admin","manager","technical","gudang"].includes(me.role)) {
  const link=document.createElement("a");
  link.className="btn secondary";link.href="/inventory/monthly-research";
  link.textContent="Monthly Research Lab · JUSTINDO";
  $("view").prepend(link);
 }
 await runForecast();
}
async function runForecast(){
 try{let sku=$("sku").value,h=$("horizon").value,d=await api("/v1/ai/forecast?sku="+encodeURIComponent(sku)+"&horizon="+h);
 let hist=d.history.slice(-12).map(x=>({value:x.units,week:x.week,pred:false}));
 let pred=d.forecast.map(x=>({value:x.predicted_units,week:x.week,pred:true}));
 let bars=hist.concat(pred),m=Math.max(...bars.map(x=>x.value),1);
 $("forecastResult").innerHTML='<div class="grid"><div class="card"><div class="kpi-lbl">Next Week Forecast</div><div class="kpi">'+d.forecast[0].predicted_units+'</div><span class="small">Simulated units</span></div><div class="card"><div class="kpi-lbl">Rolling MAE</div><div class="kpi">'+d.metrics.rolling_mae_units+'</div><span class="small">Units</span></div><div class="card"><div class="kpi-lbl">Rolling WMAPE</div><div class="kpi">'+d.metrics.rolling_wmape_pct+'%</div><span class="small">On synthetic time-series</span></div><div class="card"><div class="kpi-lbl">Model</div><div class="kpi" style="font-size:17px">4-week MA</div><span class="small">Baseline · Not LLM</span></div></div>'+
 '<div class="card"><h2>SKU Demand — Synthetic History + Forecast</h2><div class="chart">'+bars.map(x=>'<div class="bar '+(x.pred?'pred':'')+'" style="height:'+Math.max(4,x.value/m*100)+'%" title="'+escapeHtml(x.week)+' · '+x.value+' units"></div>').join("")+'</div><div class="line"><span class="small">■ Blue: history (last 12 weeks)</span><span class="small" style="color:#129d88">■ Green: forecast ('+h+' weeks)</span></div><p class="note">'+escapeHtml(d.disclaimer)+'</p></div>';
 }catch(e){fail(e)}
}
async function hybridLab(){
 const meta=await api("/v1/ai/hybrid-cases");
 let info=headline("AI-02 / PRIMARY RESEARCH","Hybrid Semantic Matching Lab","Demonstrasi nyata BM25 + neural multilingual embeddings + Reciprocal Rank Fusion (RRF). Neural embedding dihitung sebelumnya pada GitHub Actions, hanya untuk query sintetis yang tersedia.");
 if(!meta.available){
  $("view").innerHTML=info+'<section class="card"><h2>Menunggu Model Embedding</h2><p class="sub">Aset embedding multilingual belum dibangun. API tidak menggunakan skor dense palsu atau fallback diam-diam. Setelah pipeline GitHub Actions berhasil, contoh query sintetis akan tersedia.</p><span class="tag unknown">NEURAL_ASSET_NOT_READY</span></section>';
  return;
 }
 let opts=meta.cases.map(x=>'<option value="'+escapeHtml(x.id)+'">'+escapeHtml(x.id+' · '+x.text)+'</option>').join("");
 $("view").innerHTML=info+
  '<div class="grid"><div class="card"><div class="kpi-lbl">Encoder</div><div class="kpi" style="font-size:14px">Multilingual MiniLM</div><span class="small">Pretrained actual neural model</span></div><div class="card"><div class="kpi-lbl">Vector Dimension</div><div class="kpi">'+meta.dimensions+'</div></div><div class="card"><div class="kpi-lbl">Neural Inference</div><div class="kpi" style="font-size:16px">Offline · Cached</div><span class="small">No arbitrary live encoding</span></div><div class="card"><div class="kpi-lbl">Expert Validation</div><div class="kpi">Pending</div></div></div>'+
  '<section class="card"><div class="toolbar"><h2>Hybrid Retrieval Test — Synthetic Queries</h2><span class="tag unknown">RESEARCH DEMO ONLY</span></div><label>Inquiry Demo (pre-embedded)</label><select id="hybridcase">'+opts+'</select><p class="note">'+escapeHtml(meta.notice)+'</p><div class="actions"><button class="btn" onclick="runHybridDemo()">Bandingkan BM25 / Dense / RRF</button><button class="btn secondary" onclick="navigate(\'inquiries\')">Buka Workflow ERP</button></div><div id="hybridresult"></div></section>'+
  '<div class="grid two"><div class="card"><h2>Research Validity Boundary</h2><p class="sub">Ranking pada contoh developer-authored bukan evaluasi pakar. Untuk paper dibutuhkan label 0–3 dari Technical, pemisahan train/dev/test, baselines, nDCG@5, MRR, P95 latency end-to-end.</p></div><div class="card"><h2>Evidence & Provenance</h2><p class="sub">Atribut halal/regulatory selalu UNKNOWN tanpa dokumen terverifikasi. Tidak ada keputusan otomatis; rekomendasi perlu validasi Technical dan persetujuan Manager.</p></div></div>';
 await runHybridDemo();
}
async function runHybridDemo(){
 const area=$("hybridresult");
 if(!area)return;
 try{
  const id=$("hybridcase").value;
  const d=await api("/v1/ai/hybrid-evaluate?case_id="+encodeURIComponent(id));
  const rankings=(title,arr)=>'<div class="card"><h3>'+title+'</h3><p class="small">'+arr.map((sku,i)=>(i+1)+'. '+escapeHtml(sku)).join(' · ')+'</p></div>';
  area.innerHTML='<div style="margin-top:18px"><div class="grid"><div class="card"><div class="kpi-lbl">Model</div><div class="kpi" style="font-size:12px">'+escapeHtml(d.model_id)+'</div><div class="small">Revision '+escapeHtml(d.model_revision.slice(0,12))+'</div></div><div class="card"><div class="kpi-lbl">Query</div><div class="kpi" style="font-size:12px">'+escapeHtml(d.case_id)+'</div><div class="small">Synthetic authored case</div></div><div class="card"><div class="kpi-lbl">RRF Parameter</div><div class="kpi">k=60</div></div><div class="card"><div class="kpi-lbl">Measured Runtime</div><div class="kpi">'+escapeHtml(d.retrieval_only_latency_ms)+' ms</div><div class="small">Retrieval only; excludes neural encoding</div></div></div>'+
  '<div class="grid">'+rankings("BM25 Ranking",d.lexical_skus)+rankings("Neural Dense Ranking",d.dense_skus)+rankings("Hybrid RRF Ranking",d.hybrid_skus)+'</div>'+
  '<div class="card"><h2>RRF Candidate Ranking & Uncertainty</h2><div class="tablewrap"><table><thead><tr><th>Rank</th><th>SKU</th><th>BM25</th><th>Dense</th><th>Cosine</th><th>RRF Score</th><th>Evidence</th></tr></thead><tbody>'+d.ranked_candidates.map(x=>'<tr><td>#'+x.rank+'</td><td><b>'+escapeHtml(x.sku)+'</b></td><td>'+x.bm25_rank+'</td><td>'+x.dense_rank+'</td><td>'+x.dense_cosine+'</td><td>'+x.rrf_score+'</td><td><span class="tag unknown">'+escapeHtml(x.constraint_status)+'</span></td></tr>').join("")+'</tbody></table></div><p class="note">'+escapeHtml(d.notes)+'</p><p class="note">Developer-authored illustrative label: '+escapeHtml(d.developer_authored_expected_sku)+' (not expert ground truth).</p></div></div>';
 }catch(e){area.innerHTML='<div class="card error">'+escapeHtml(e.message)+'</div>';fail(e)}
}
async function aiSystemStatus(){
 const [status,ready]=await Promise.all([api("/v1/ai/system-status"),api("/readyz")]);
 const record=(label,val)=>'<div class="card"><div class="kpi-lbl">'+escapeHtml(label)+'</div><div class="kpi" style="font-size:17px">'+escapeHtml(val)+'</div></div>';
 const qc=["admin","technical","manager"].includes(me.role)
  ?await api("/v1/ai/catalog-smoke").catch(()=>null):null;
 const services=status.components.map(x=>'<tr><td><b>'+escapeHtml(x.id)+'</b></td><td>'+escapeHtml(x.method)+'</td><td><span class="tag '+(x.mode.includes("ONLINE")?"":"unknown")+'">'+escapeHtml(x.mode)+'</span></td><td>'+escapeHtml(x.data)+'</td></tr>').join("");
 $("view").innerHTML=headline("SYSTEM OBSERVABILITY / LIVE DATA","AI & Cloud System Status",
 "Status aktual dihitung oleh backend. Ini inventory kemampuan, BUKAN pengukuran akurasi.")+
 '<div class="grid">'+record("Catalog Source",status.data_source)+record("Database",status.database_backend.toUpperCase())+record("Persistent Storage",status.persistent_database?"YES":"NO — EPHEMERAL")+
 record("Neural Fixed-Query Lab",status.components.find(x=>x.id==="AI-02-NEURAL")?.trained_ml_model?"PRECOMPUTED ACTIVE":"UNAVAILABLE")+
 record("Expert Reviews",status.expert_review_count)+'</div>'+
 '<div class="card"><div class="toolbar"><h2>Component Execution Modes</h2><span class="tag unknown">NO VALIDATED COMPANY MODEL</span></div><div class="tablewrap"><table><thead><tr><th>Module</th><th>Implemented Method</th><th>Runtime Mode</th><th>Data Scope</th></tr></thead><tbody>'+services+'</tbody></table></div>'+
 '<p class="note">Database health: '+escapeHtml(ready.ready?"READY":"NOT READY")+' · product records: '+status.product_count+' · inquiry records: '+status.inquiry_count+'. No passwords, connection strings or customer requirements are exposed.</p></div>'+
 (qc?'<div class="card"><h2>Live Catalog Quality Smoke (NOT Scientific Accuracy)</h2><p class="sub">Pemeriksaan kesesuaian nama rasa/bentuk pada katalog aktif: '+qc.constraints_passed+' / '+qc.constraints_total+' kasus developer-defined. Hasil ini bukan Precision@5, bukan bukti pakar dan tidak menunjukkan kelayakan formulasi.</p><div class="tablewrap"><table><tr><th>Test Case</th><th>Expected Flavor</th><th>Top Candidate</th><th>Constraint</th></tr>'+qc.scenarios.map(x=>'<tr><td>'+escapeHtml(x.case)+'</td><td>'+escapeHtml(x.requirement)+'</td><td>'+escapeHtml(x.top_name||"NO MATCH")+'</td><td>'+escapeHtml(x.constraint_consistency)+'</td></tr>').join("")+'</table></div></div>':'')+
 '<div class="grid two"><div class="card"><h2>AI-02 Research Workflow</h2><p class="sub">Pretrained neural vectors: GitHub Actions offline → versioned synthetic fixtures → cosine dense ranking → RRF hybrid fusion. FastAPI receives new arbitrary inquiries but currently ranks them with BM25 only.</p><button class="btn" onclick="navigate(\'hybrid\')">Test Precomputed Neural Demo</button></div><div class="card"><h2>Still Pending Before Research/Production</h2>'+status.limitations.map(s=>'<p class="small">• '+escapeHtml(s)+'</p>').join("")+'<button class="btn secondary" onclick="navigate(\'research\')">Review Scientific Readiness</button></div></div>';
}
async function aiDataReadiness(){
 const [d,quality]=await Promise.all([api("/v1/ai/demo-readiness"),api("/v1/research/company-data-gates")]);
 const status=(ok)=>'<span class="tag '+(ok?"":"unknown")+'">'+(ok?"DEMO PASS":"NEEDS CHECK")+'</span>';
 const rows=d.modules.map(x=>'<tr><td><b>'+escapeHtml(x.id)+'</b></td><td>'+escapeHtml(x.mode)+'</td><td>'+status(x.status!=="ATTENTION")+'</td><td>'+escapeHtml(x.note)+'</td></tr>').join("");
 const gatesTable=quality.gates.map(g=>'<tr><td><b>'+escapeHtml(g.id)+'</b></td><td><span class="tag unknown">PENDING</span></td><td>'+escapeHtml(g.reason)+'</td></tr>').join("");
 const facts=d.company_fact_readiness;
 const factRows=[
  ["Orders saved",facts.stored_order_count],["Eligible orders",facts.eligible_order_count],
  ["Bundling minimum met",facts.bundling_ready?"YES":"NO"],
  ["Forecast-ready SKUs",facts.forecast_ready_sku_count]
 ].map(x=>'<div class="card"><div class="kpi-lbl">'+x[0]+'</div><div class="kpi">'+escapeHtml(x[1])+'</div></div>').join("");
 $("view").innerHTML=headline("AI / DEMO CONTROL","Demo Readiness & Dataset Governance",
 "Preflight membaca kondisi aplikasi tanpa mengubah data perusahaan. PASS hanya berarti pemeriksaan fungsional, bukan akurasi ilmiah.")+
 '<div class="warning"><strong>'+escapeHtml(d.demo_preflight_pass?"AI DEMO FUNCTIONAL SMOKE: PASS":"PERLU PEMERIKSAAN SEBELUM DEMO")+
 '</strong> · Company-trained and validated models: NO. AI-03/04 synthetic mode is separate from company-attested order data. Live visual UAT tetap diperlukan.</div>'+
 '<div class="card"><div class="toolbar"><h2>Status seluruh AI</h2><button class="btn secondary" onclick="aiDataReadiness()">Periksa ulang</button></div>'+
 '<div class="tablewrap"><table><tr><th>Modul</th><th>Mode Eksekusi</th><th>Smoke</th><th>Catatan</th></tr>'+rows+'</table></div></div>'+
 '<div class="card"><h2>Validasi Dataset dan Training — Data Perusahaan</h2>'+
 '<p class="note">Status secara langsung dari database, bukan asumsi: katalog belum diverifikasi '+escapeHtml(quality.supplier_catalog_unverified)+' SKU; stok UNKNOWN '+escapeHtml(quality.gates.find(g=>g.id==="WMS")?.sku_stock_unknown)+'; Sales Order '+escapeHtml(quality.company_order_records)+'; label non-UAT '+escapeHtml(quality.pilot_nonuat_relevance_labels)+'. Label non-UAT bukan otomatis label pakar independen.</p>'+
 '<div class="tablewrap"><table><tr><th>Modul</th><th>Gate</th><th>Bukti yang Dibutuhkan</th></tr>'+gatesTable+'</table></div>'+
 '<p class="small">Training AI-02: offline MiniLM, setelah consent, 0–3 expert gold labels dan split held-out. Training AI-04: >=24 minggu KG lengkap per SKU dengan dokumen verifikasi Finance; hasil model belum boleh langsung dipromosikan. Stock opname bukan syarat training lexical matching, tetapi wajib untuk availability/reorder.</p></div>'+
 '<div class="toolbar"><h2>AI-03 & AI-04 — Kesiapan Transaksi Riil</h2><span class="tag unknown">COMPANY ATTESTED ≠ VERIFIED BY FINANCE</span></div>'+
 '<div class="grid">'+factRows+'</div>'+
 '<div class="card"><h2>Aturan kualitas data</h2><p class="small">AI-03 membutuhkan ≥10 order selesai/terkonfirmasi yang berbeda, beserta pasangan SKU asli. AI-04 baseline membutuhkan ≥8 minggu penjualan berurutan; pelatihan ML khusus memerlukan minimal 24 minggu lengkap, validasi Finance, dan temporal holdout. Minggu yang hilang tidak dianggap nol. Tidak ada auto-selling, retraining, atau pemesanan otomatis.</p>'+
 (me.role==="technical"?'<p class="note">Technical: bagian operasional Sales/Forecast dibatasi berdasarkan role. Pantau readiness di atas atau buka AI-02 Research Evidence.</p>':
 '<div class="actions"><button class="btn secondary" onclick="navigate(\'bundling\')">AI-03 Synthetic Demo</button><button class="btn secondary" onclick="navigate(\'forecast\')">AI-04 Synthetic Demo</button>'+
 '<button class="btn" onclick="runCompanyBundling()">Lihat Aturan dari Data Perusahaan</button></div><div id="companyRules"></div>'+
 '<div class="note"><b>Eksperimen 2025 tanpa Juni:</b> Jika source penjualan hanya berisi grup produk tanpa invoice, unggah JSON proxy basket untuk menghitung asosiasi sementara tanpa menyimpan data ke Neon. Hasil tidak berstatus invoice-verified.</div>'+
 '<div class="actions"><input type="file" id="aiProxyFile" accept=".json,application/json"><button class="btn secondary" onclick="runProxyPreview()">Preview Proxy Basket (Juni Dikecualikan)</button></div><div id="aiProxyResult"></div>'+
 '<div style="margin-top:15px"><label>Forecast dari data perusahaan (SKU)</label><div class="actions"><input id="companySku" placeholder="SKU asli dari katalog" maxlength="80" style="max-width:280px"><button class="btn" onclick="runCompanyForecast()">Periksa Prediksi Riil</button></div></div><div id="companyForecast"></div>')+'</div>'+
 (me.role==="admin"?'<div class="card"><h2>Admin: Impor Sales Facts dengan Dokumen Asli</h2>'+
 '<p class="note">PENTING: hanya gunakan dokumen perusahaan yang telah diberikan izin dan diperiksa Finance. Jangan unggah file Excel mentah, data customer, atau UAT sintetis. File JSON berisi orders:[{order_ref, order_date, status, lines:[{sku,qty}]}]. Semua qty wajib kilogram (unit: "KG"), konversi dari satuan sumber harus disimpan di register Finance. Tidak ada reset/update: order_ref unik dan append-only.</p>'+
 '<label>Nomor register dokumen sumber</label><input id="aiFactRef" placeholder="FIN-REGISTER-2026-001" maxlength="100">'+
 '<label>File JSON berisi hanya order teranonimkan</label><input type="file" id="aiFactFile" accept=".json,application/json">'+
 '<div class="actions"><button class="btn" onclick="submitAISalesFacts()">Impor hanya data yang sudah diaudit</button>'+
 '<button class="btn secondary" onclick="downloadReport(\'/v1/reports/ai_sales_facts\',\'csv\')">CSV Register</button></div><div id="aiImportStatus"></div></div>':"")+
 '<div class="card"><h2>Poin Verifikasi Demo Terakhir</h2><p class="small">1. Login tiap role; 2. Inquiry baru Sales; 3. Matching tersimpan sekali; 4. Technical review label 0–3; 5. Manager approval; 6. Gudang tidak melihat inquiry; 7. AI-03/AI-04 demo tetap dipisah dari sumber perusahaan; 8. Semua laporan ekspor tersedia.</p>'+
 '<p class="note">Siapkan 1–2 skenario contoh anonim dan screenshot cadangan. Hindari klaim zero-bug atau akurasi AI sebelum UAT dengan data perusahaan berizin.</p></div>';
}
async function runProxyPreview(){
 const inp=$("aiProxyFile"),target=$("aiProxyResult");
 if(!inp?.files?.length){toast("Pilih JSON proxy basket dari data 2025 yang sudah disamarkan",true);return}
 try{
  const data=JSON.parse(await inp.files[0].text());
  if(data.assumption!=="USER_ASSUMED_CO_PURCHASE_PROXY"||data.acknowledge_not_invoice_verified!==true)
   throw Error("File harus diberi klasifikasi asumsi dan bukan invoice tervalidasi");
  const result=await api("/v1/ai/bundling-proxy-preview","POST",data);
  target.innerHTML='<div class="warning">EXPLORATORY — NOT VERIFIED SAME INVOICE. Tidak tersimpan ke database. Grup: '+result.eligible_proxy_groups+
  ', grup multi-SKU: '+result.multi_sku_groups+', aturan: '+result.rule_count+', Juni dikecualikan: '+result.excluded_june_groups+'.</div>'+
  (result.rules?.length?'<div class="tablewrap"><table><tr><th>SKU A</th><th>SKU B</th><th>Jumlah grup</th><th>Support</th><th>Confidence</th><th>Lift</th></tr>'+
   result.rules.map(x=>'<tr><td>'+escapeHtml(x.antecedent_sku)+'</td><td>'+escapeHtml(x.recommended_sku)+'</td><td>'+x.proxy_co_groups+'</td><td>'+x.support+'</td><td>'+x.confidence+'</td><td>'+x.lift+'</td></tr>').join("")+'</table></div>':"");
 }catch(e){fail(e);if(target)target.textContent="Preview gagal: "+e.message}
}
async function runCompanyBundling(){
 try{const d=await api("/v1/ai/bundling-company");
  const holder=$("companyRules");
  if(!holder)return;
  holder.innerHTML='<div class="note"><b>Status:</b> '+escapeHtml(d.status)+' · '+escapeHtml(d.basket_count)+' order eligible.</div>'+
   (d.rules?.length?'<div class="tablewrap"><table><tr><th>SKU A</th><th>SKU B</th><th>Support</th><th>Confidence</th><th>Lift</th></tr>'+
      d.rules.map(x=>'<tr><td>'+escapeHtml(x.antecedent_sku)+'</td><td>'+escapeHtml(x.recommended_sku)+'</td><td>'+x.support+'</td><td>'+x.confidence+'</td><td>'+x.lift+'</td></tr>').join("")+'</table></div>':'<p class="small">Data belum mencukupi atau tidak ada aturan sesuai ambang. Tidak mengambil hasil synthetic sebagai pengganti.</p>')+
    '<button class="btn secondary" onclick="downloadReport(\'/v1/reports/ai_bundling_company\',\'pdf\')">Report PDF</button>';
 }catch(e){fail(e)}
}
async function runCompanyForecast(){
 try{
 const sku=String($("companySku")?.value||"").trim().toUpperCase();
 if(sku.length<3){toast("Masukkan SKU riil dengan benar",true);return}
 const d=await api("/v1/ai/forecast-company?sku="+encodeURIComponent(sku)+"&horizon=4");
 $("companyForecast").innerHTML='<div class="note"><b>SKU '+escapeHtml(sku)+'</b> · '+escapeHtml(d.status)+
   ' · '+escapeHtml(d.reason||d.method||"")+'</div>'+
 (d.forecast?.length?'<div class="tablewrap"><table><tr><th>Week</th><th>Prediction (same unit as source)</th></tr>'+
    d.forecast.map(x=>'<tr><td>'+escapeHtml(x.week)+'</td><td>'+escapeHtml(x.predicted_units)+'</td></tr>').join("")+
   '</table></div><p class="note">Backtest WMAPE: '+escapeHtml(d.metrics?.rolling_wmape_pct)+'% pada data tercatat; belum validasi independen.</p>':"")+
 '<button class="btn secondary" onclick="downloadReport(\'/v1/reports/ai_forecast_company\',\'pdf\')">Report Kesiapan Forecast</button>';
 }catch(e){fail(e)}
}
async function submitAISalesFacts(){
 const out=$("aiImportStatus");const input=$("aiFactFile");const doc=$("aiFactRef").value.trim();
 if(!input.files?.length||doc.length<8){toast("File JSON dan nomor dokumen sumber wajib diisi",true);return}
 try{
  const parsed=JSON.parse(await input.files[0].text());
  if(!Array.isArray(parsed.orders)||!parsed.orders.length){throw Error("JSON wajib mempunyai array orders non-kosong")}
  if(parsed.orders.length>200){throw Error("Maksimum 200 order per batch")}
  if(!confirm("Konfirmasi: "+parsed.orders.length+" order benar-benar berasal dari dokumen perusahaan berizin, telah disamarkan, dan bukan data simulasi/UAT?"))return;
  const r=await api("/v1/admin/ai-sales-facts/import","POST",{
    confirmation:"IMPORT COMPANY ATTESTED SALES FACTS",source_document_ref:doc,
    source_authorized:true,orders:parsed.orders
  });
  out.innerHTML='<p class="note">Import selesai: '+escapeHtml(r.orders)+' order, '+escapeHtml(r.lines)+' item. Data disimpan sebagai COMPANY_ATTESTED (bukan akurasi AI).</p>';
  await aiDataReadiness();
 }catch(e){fail(e);if(out)out.textContent="Import dibatalkan/gagal: "+e.message}
}

async function researchEvidence(){
 const [m,r,e,q,training]=await Promise.all([
    api("/v1/research/methodology"),api("/v1/research/readiness"),api("/v1/research/evaluation"),api("/v1/research/quality-demo"),api("/v1/research/training-readiness")
 ]);
 const kpi=(caption,n,detail)=>'<div class="card"><div class="kpi-lbl">'+caption+'</div><div class="kpi">'+escapeHtml(n)+'</div><span class="small">'+detail+'</span></div>';
 const steps=m.pipeline.map((step,i)=>'<div style="display:flex;gap:12px;align-items:start;padding:10px 0;border-bottom:1px solid #ecf0f5"><span class="tag">'+(i+1)+'</span><span class="small" style="color:#263b57;font-size:12px">'+escapeHtml(step)+'</span></div>').join("");
 const stages=m.models.map(x=>'<tr><td><b>'+escapeHtml(x.name)+'</b></td><td>'+escapeHtml(x.mechanism)+'</td><td><span class="tag unknown">'+escapeHtml(x.deployment)+'</span></td><td>'+ (x.trained_on_company_data?'YES':'NO')+'</td></tr>').join("");
 const gateLabels={"all_evaluation_candidates_judged":"Semua kandidat mempunyai label","independent_expert_review_proven":"Independent expert review","heldout_split_verified":"Locked held-out test set","label_adjudication_completed":"Expert adjudication","representative_company_dataset_available":"Dataset representatif perusahaan","paired_bm25_dense_hybrid_same_queries":"Paired BM25 / dense / hybrid"};
 let gates=Object.entries(r.gates).map(([key,ok])=>'<tr><td>'+escapeHtml(gateLabels[key]||key)+'</td><td><span class="tag '+(ok?'':'unknown')+'">'+(ok?'VERIFIED':'PENDING')+'</span></td></tr>').join("");
 const scores=e.results.length?e.results.map(x=>'<tr><td>'+escapeHtml(x.method)+'</td><td>'+x.fully_judged_runs+'</td><td>'+x.exploratory_mean_ndcg_at_5+'</td><td>'+x.exploratory_mrr_at_5+'</td><td><span class="tag unknown">Exploratory only</span></td></tr>').join(""):'<tr><td colspan="5" class="empty">Belum ada run dengan semua kandidat diberi label Technical 0–3. Tidak ada klaim akurasi.</td></tr>';
 const rubric=Object.entries(r.expert_rubric).map(([label,meaning])=>'<tr><td><b>'+label+'</b></td><td>'+escapeHtml(meaning)+'</td></tr>').join("");
 $("view").innerHTML=headline("RESEARCH / SCIENTIFIC VALIDATION","AI Research Evidence & Model Evaluation",
 "Halaman transparansi akademik: data cleansing, model ML, training, label pakar, kesiapan dataset, dan hasil pengujian. Angka sintetis tidak boleh disebut akurasi PT. Liliang.")+
 '<div class="warning"><strong>RESEARCH STATUS: NOT VALIDATED.</strong> Pretrained neural model sudah dijalankan pada 10 inquiry sintetis. Model belum fine-tuned dengan data PT. Liliang, belum ada expert-labelled held-out set, dan belum ada bukti percepatan kerja.</div>'+
 '<div class="grid">'+kpi("Workflow Matching Runs",r.evaluation_runs_total,"Data pilot tersimpan")+
 kpi("Fully Expert-Labelled Runs",r.fully_labelled_runs,"Setiap kandidat harus dinilai")+
 kpi("Candidate Review Coverage",r.candidate_label_coverage_pct+"%","Cakupan review, BUKAN akurasi")+
 kpi("Validated Model",0,"Belum ada hasil held-out")+'</div>'+
 '<div class="grid two"><div class="card"><h2>1. Dataset Cleansing & Preparation</h2><p class="sub">Audit asal data dan izin → schema validation → missing value / UNKNOWN → PII quarantine → Unicode & sinonim ID/EN → deduplication → taxonomy/SKU matching → leakage-safe split → dataset fingerprint → review Technical.</p>'+
 '<p class="small"><b>Benchmark sintetis (dipisahkan dari katalog perusahaan):</b> '+escapeHtml(q.product_quality?.accepted??"N/A")+' SKU contoh, '+escapeHtml(q.inquiry_quality?.accepted??"N/A")+' inquiry contoh; karantina '+escapeHtml(q.product_quality?.quarantined??"N/A")+' SKU / '+escapeHtml(q.inquiry_quality?.quarantined??"N/A")+' inquiry. <b>Bukan</b> hasil QA katalog PDF.</p>'+
 '<div class="note" style="padding:12px;background:#f0f6fc;border-radius:10px">Katalog PT. Li Liang: <b>1.452 SKU di Neon</b> (sumber PDF, pending Technical verification); 3 baris katalog dikarantina saat impor. Ini adalah <b>import QA</b>, bukan pelatihan model atau nilai akurasi.</div><h3 style="margin-top:18px">Reproducible Processing Pipeline</h3>'+steps+
 '<p class="note">Audit data dilakukan di modul research/data_pipeline.py. Pipeline pengujian memakai data sintetis, bukan dataset internal perusahaan.</p></div>'+
 '<div class="card"><h2>2. Machine Learning & Training</h2><p class="sub"><b>Current:</b> Multilingual MiniLM sebagai pretrained encoder (frozen, 384 dimensi); BM25 lexical; RRF deterministic. Tidak ada supervised fine-tuning pada data PT. Liliang.</p>'+
 '<div class="tablewrap"><table class="research-models"><thead><tr><th>Model</th><th>Methods</th><th>Deployment</th><th>Company-trained?</th></tr></thead><tbody>'+stages+'</tbody></table></div>'+
 '<h3 style="margin-top:16px">Rencana Fine-tuning</h3><p class="small">'+escapeHtml(m.training_plan.fine_tune_algorithm)+'. Dataset menggunakan pasangan inquiry–SKU berlabel pakar dan split berdasarkan proyek/customer dan waktu. Model harus mengungguli baseline held-out sebelum deployment.</p></div></div>'+
 '<div class="grid two"><div class="card"><h2>3. Technical Labeling Rubric (0–3)</h2><div class="tablewrap"><table><thead><tr><th>Grade</th><th>Judgment</th></tr></thead><tbody>'+rubric+'</tbody></table></div><p class="note">Penilaian relevansi berbeda dari tombol ACCEPT/REJECT sebagai keputusan workflow. Kasus NEEDS_INFO tidak dianggap label final.</p><button class="btn secondary" onclick="navigate(\'inquiries\')">Buka Inquiry & Technical Review →</button></div>'+
 '<div class="card"><h2>4. Scientific Readiness Gates</h2><div class="tablewrap"><table><thead><tr><th>Evaluation requirement</th><th>Status</th></tr></thead><tbody>'+gates+'</tbody></table></div><p class="note">Cakupan review tidak membuktikan akurasi; evaluasi yang sah membutuhkan expert labels, held-out test, dan paired comparison.</p></div></div>'+
 '<section class="card"><div class="toolbar"><h2>5. Model Performance Evidence</h2><span class="tag unknown">'+escapeHtml(e.status)+'</span></div><div class="tablewrap"><table><thead><tr><th>Method</th><th>Fully judged</th><th>Mean nDCG@5</th><th>MRR@5</th><th>Claim</th></tr></thead><tbody>'+scores+'</tbody></table></div><p class="note">nDCG@5 & MRR@5 are calculated only when the complete candidate set has valid 0–3 expert labels. Results remain exploratory until independent held-out testing.</p>'+
 '<p class="note">'+escapeHtml(e.warnings.join(' '))+'</p></section>'+
 '<div class="card"><h2>6. Training Readiness — Real Data Gate</h2>'+
 '<p class="sub">Belum melakukan fine-tuning PT. Li Liang. Katalog supplier hanya candidate corpus. Untuk training supervised wajib ada pasangan <b>inquiry × SKU</b> yang dinilai Technical 0–3, evidence/provenance, izin penggunaan data, dan split anti-leakage.</p>'+
 '<div class="grid">'+kpi("Supplier SKU Candidates",training.catalog_sku_count,"Katalog PDF, bukan expert labels")+
 kpi("Qualified Research Labels",training.qualified_expert_labels,"Tidak termasuk review akun UAT")+
 kpi("Locked Test Set",training.locked_heldout_test?"READY":"PENDING","Belum bisa klaim nDCG@5 / MRR@5")+
 kpi("Fine-Tuned Models",training.company_fine_tuned_model_count,"Belum ada training domain")+'</div>'+
 '<div class="tablewrap"><table><thead><tr><th>Stage</th><th>Status</th><th>Evidence / Requirement</th></tr></thead><tbody>'+
 training.gates.map(x=>'<tr><td><b>'+escapeHtml(x.stage)+'</b></td><td><span class="tag '+(x.ready?'':'unknown')+'">'+(x.ready?'READY':'PENDING')+'</span></td><td>'+escapeHtml(x.requirement)+'</td></tr>').join("")+'</tbody></table></div>'+
 '<p class="note">Untuk mengaktifkan training diperlukan: izin data perusahaan, history inquiry nyata yang dianonimkan, label 0–3 Technical, dan dokumen data provenance. Proses train/evaluate offline; tidak di Render Free dan tidak mengirim data perusahaan ke GitHub publik.</p></div>'+
 '<div class="card"><h2>7. Jawaban untuk Dosen Pembimbing</h2><p class="sub"><b>Akurasi:</b> belum diklaim; diuji dengan nDCG@5/MRR pada gold standard Technical.<br><b>Training:</b> model MiniLM pretrained eksternal; PT. Liliang fine-tuning belum dilakukan.<br><b>Cleansing:</b> normalisasi, karantina PII, dedup, validasi atribut dan split anti-leakage.<br><b>Keunggulan ML:</b> pretrained embeddings menangkap kemiripan semantik lintas bahasa; BM25 efisien untuk istilah exact; RRF memadukan ranking tanpa menyamakan skala skornya.</p><p class="note">Kesimpulan efektivitas memerlukan eksperimen E1–E5 pada dataset yang mendapat izin dan label pakar.</p></div>';
}
async function uatRoles(){
 const source=await api("/v1/users");
 const rows=source.filter(x=>/^(sales|technical|manager|gudang)$/.test(x.role));
 $("view").innerHTML=headline("ADMIN / FIVE ROLES","UAT Role Accounts",
 "Membuat empat akun UAT di PostgreSQL. Password unik dihasilkan server dan ditampilkan satu kali; jangan tampilkan halaman hasil ketika screen-sharing.")+
 '<div class="grid two"><div class="card"><h2>One-Time Account Provisioning</h2><p class="sub">Admin sudah aktif. Siapkan Sales, Technical, Manager Operasional, dan Gudang; identitas uat-...@liliang.local adalah akun percobaan, bukan alamat email perusahaan sebenarnya.</p><button class="btn" id="bootstraproles">Generate Empat Akun UAT</button><p class="note">Tidak akan menimpa password akun yang sudah ada. Simpan kredensial secara pribadi; server hanya menyimpan hash Argon2.</p></div><div class="card"><h2>Current Operational Roles</h2><div class="tablewrap"><table><tr><th>Email</th><th>Role</th></tr>'+rows.map(x=>'<tr><td>'+escapeHtml(x.email)+'</td><td>'+escapeHtml(x.role)+'</td></tr>').join("")+'</table></div></div></div><section class="card" id="uatsecrets" style="display:none"></section>';
 $("bootstraproles").onclick=async()=>{
  if(!confirm("Buat akun UAT empat role dengan password unik sekali tampil? Lanjutkan tanpa screen sharing."))return;
  try{
   const r=await api("/v1/admin/uat/bootstrap","POST",{confirmation:"CREATE UAT ROLES"});
   const area=$("uatsecrets");area.style.display="block";
   area.innerHTML='<h2>ONE-TIME ACCESS CREDENTIALS</h2><p class="error">SIMPAN SEKARANG SECARA AMAN. Password tidak bisa ditampilkan ulang.</p><div class="tablewrap"><table><tr><th>Role</th><th>Email</th><th>Password (sekali tampil)</th><th>Status</th></tr>'+
    r.roles.map(x=>'<tr><td>'+escapeHtml(x.role)+'</td><td>'+escapeHtml(x.email)+'</td><td><code>'+escapeHtml(x.password_once||"Existing — not disclosed")+'</code></td><td>'+escapeHtml(x.status)+'</td></tr>').join("")+'</table></div>';
   toast("UAT accounts provisioned. Simpan kredensial secara aman.");
  }catch(e){fail(e)}
 };
}
async function migration(){
 const [preview,imports]=await Promise.all([api("/v1/admin/catalog/reset-preview"),api("/v1/admin/catalog/imports")]);
 const counts=preview.counts;
 $("view").innerHTML=headline("ADMIN / MASTER DATA GOVERNANCE","Catalog Migration",
 "Reset demo HARUS dilakukan secara sadar dan diarsipkan. Dataset PDF katalog masuk melalui browser Admin dan tidak dikomit ke GitHub.")+
 '<div class="grid two"><div class="card"><h2>1. Archive & Reset Demo Transactions</h2><p class="sub">Produk: '+counts.products+' | Inquiry: '+counts.inquiries+' | Matching: '+counts.runs+' | Reviews: '+counts.reviews+'. Semua akun dan audit events tetap tersimpan.</p><p class="note">'+escapeHtml(preview.safety)+'</p>'+
 '<label>Ketik konfirmasi RESET DEMO ONLY</label><input id="resetconfirm" placeholder="RESET DEMO ONLY"><button class="btn danger" id="resetdemo" '+(!preview.demo_reset_allowed?"disabled":"")+'>Archive & Reset Demo</button><div id="resetresult"></div></div>'+
 '<div class="card"><h2>2. Import 1.452 Produk Hasil Cleansing</h2><p class="sub">Gunakan berkas <b>catalog_import_ready.json</b> (dari ChatGPT). 3 baris duplikat/konflik dikarantina. Stok tetap UNKNOWN sampai Gudang mengisi data sebenarnya. Import atomik dan hanya pada katalog aktif kosong.</p>'+
 '<label>Pilih JSON Import-ready</label><input type="file" id="importfile" accept=".json,application/json"><button class="btn" id="importcatalog" '+(counts.products?"disabled":"")+'>Impor Katalog Private ke Neon</button><div id="importresult"></div></div></div>'+
 '<div class="card"><h2>Catalog Import History</h2><p class="sub">'+imports.imports.length+' batch tercatat. PDF bukan data stok atau penjualan riil.</p><div class="tablewrap"><table><tr><th>Imported</th><th>Count</th><th>Source</th><th>Validation</th></tr>'+imports.imports.map(x=>'<tr><td>'+escapeHtml(x.at)+'</td><td>'+x.items_imported+'</td><td>'+escapeHtml(x.source_file)+'</td><td>'+escapeHtml(x.source_classification)+'</td></tr>').join("")+'</table></div></div>';
 $("resetdemo").onclick=async()=>{
  if($("resetconfirm").value!=="RESET DEMO ONLY"){toast("Konfirmasi tidak cocok",true);return}
  if(!confirm("LAST CONFIRMATION: Arsipkan lalu bersihkan produk dan seluruh inquiry/matching demo saat ini? Akun dan audit log TIDAK dihapus."))return;
  try{const r=await api("/v1/admin/catalog/reset-demo","POST",{confirmation:"RESET DEMO ONLY"});
      toast("Archived demo reset completed");await migration()}
  catch(e){fail(e)}
 };
 $("importcatalog").onclick=async()=>{
  const file=$("importfile").files[0];
  if(!file){toast("Pilih JSON hasil cleansing dulu",true);return}
  try{
   const payload=JSON.parse(await file.text());
   if(!payload.manifest||!Array.isArray(payload.products))throw Error("Invalid import manifest or products");
   if(!confirm("Impor "+payload.products.length+" SKU dari "+payload.manifest.source_file_name+" ke Neon? Data tetap memerlukan verifikasi Technical."))return;
   $("importcatalog").disabled=true;$("importresult").textContent="Import berjalan, jangan tutup tab...";
   const r=await api("/v1/admin/catalog/import","POST",payload);
   toast("Imported "+r.imported_count+" catalog records");await migration();
  }catch(e){fail(e);$("importresult").textContent=e.message;$("importcatalog").disabled=false}
 };
}

async function downloadReport(path,format="pdf"){
 try{
  const res=await fetch(path+(path.includes("?")?"&":"?")+"format="+format,{cache:"no-store",headers:{"Authorization":"Bearer "+token}});
  if(res.status===401){sessionStorage.removeItem("liliang_token");token="";loginScreen("Sesi habis. Login kembali.");return}
  if(!res.ok)throw Error("Download gagal: HTTP "+res.status);
  const blob=await res.blob(),url=URL.createObjectURL(blob);
  const disp=res.headers.get("content-disposition")||"",match=disp.match(/filename="([^"]+)"/);
  const a=document.createElement("a");a.href=url;a.download=match?match[1]:"Liliang_Report."+format;
  document.body.appendChild(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),5000);
  toast("Laporan "+format.toUpperCase()+" siap diunduh.");
 }catch(e){fail(e)}
}
async function printReport(path){
 // The browser downloads the PDF instead of opening a popup which Chrome/Edge
 // may block. User opens it locally and presses Ctrl+P.
 await downloadReport(path,"pdf");
 toast("PDF diunduh. Buka file dan tekan Ctrl+P untuk mencetak.");
}
async function reportCenter(){
 const d=await api("/v1/reports/available");
 const cards=d.reports.map(r=>{
  const p="/v1/reports/"+encodeURIComponent(r.id)+(r.id==="catalog"||r.id==="audit"?"?limit=2000":"");
  return '<div class="card"><h2>'+escapeHtml(r.title)+'</h2><p class="small">'+escapeHtml(r.id)+'</p><div class="actions">'+
  '<button class="btn" onclick="downloadReport(\''+p+'\',\'pdf\')">Download PDF</button>'+
  '<button class="btn secondary" onclick="downloadReport(\''+p+'\',\'csv\')">Export CSV</button>'+
  '<button class="btn secondary" onclick="printReport(\''+p+'\')">Cetak</button></div></div>';
 }).join("");
 $("view").innerHTML=headline("ERP / REPORTS","Report Center & Cetak Semua Transaksi",
 "Data dibaca dari Neon setiap permintaan. Akses dibatasi oleh role. PDF dan CSV dibuat oleh server tanpa cache perangkat.")+
 '<div class="card"><h2>Report Transaksi Inquiry</h2><p class="sub">Laporan per nomor Inquiry memuat customer reference, hasil BM25 Top-5, review Technical, dan keputusan Manager.</p>'+
 '<div class="actions"><input id="reportInquiry" style="max-width:220px" type="number" min="1" placeholder="Inquiry ID">'+
 '<button class="btn" id="reportPdf">PDF</button><button class="btn secondary" id="reportCsv">CSV</button>'+
 '<button class="btn secondary" id="reportPrint">Cetak</button></div></div>'+
 '<div class="toolbar"><h2>Report per Modul</h2><span class="tag unknown">LIVE DATA / SYNTHETIC AI LABELED</span></div>'+
 '<div class="grid two">'+cards+'</div><p class="note">Katalog 1.452 SKU: API mendukung limit=2000 untuk cetak seluruh data. Default 500 agar ekspor tidak terlalu berat di Render Free.</p>';
 const target=()=>{const n=Number($("reportInquiry").value);if(!Number.isInteger(n)||n<1){toast("Isi Inquiry ID yang valid",true);return null}return "/v1/reports/inquiry/"+n};
 $("reportPdf").onclick=()=>{const t=target();if(t)downloadReport(t,"pdf")};
 $("reportCsv").onclick=()=>{const t=target();if(t)downloadReport(t,"csv")};
 $("reportPrint").onclick=()=>{const t=target();if(t)printReport(t)};
}
async function auditTrail(){
 const [x,old]=await Promise.all([api("/v1/admin/audit-events?limit=200"),api("/v1/admin/catalog/imports")]);
 $("view").innerHTML=headline("ADMIN / FORENSIC AUDIT","Transaction Audit Trace",
 "Jejak permanen tindakan penting. Actor, role, operasi, entity, timestamp dan SHA-256 direkam dalam transaksi database yang sama.")+
 '<div class="card"><div class="toolbar"><h2>Latest '+x.events.length+' Transaction Events</h2><div class="actions"><button class="btn secondary" onclick="downloadReport(\'/v1/reports/audit?limit=2000\',\'pdf\')">Audit PDF</button><button class="btn secondary" onclick="downloadReport(\'/v1/reports/audit?limit=2000\',\'csv\')">Audit CSV</button><span class="tag">APPEND ONLY</span></div></div>'+
 '<div class="tablewrap"><table><tr><th>UTC Time</th><th>Actor ID / Role</th><th>Action</th><th>Entity</th><th>Trace ID</th></tr>'+
 x.events.map(y=>'<tr><td>'+escapeHtml(y.at)+'</td><td>#'+escapeHtml(y.actor_id)+' / '+escapeHtml(y.actor_role)+'</td><td><b>'+escapeHtml(y.action)+'</b></td><td>'+escapeHtml(y.entity)+' #'+escapeHtml(y.entity_id)+'</td><td><code>'+escapeHtml(y.id.slice(0,13))+'...</code></td></tr>').join("")+'</table></div>'+
 '<p class="note">Password, inquiry free-text dan isi katalog sengaja tidak disalin ke audit event. Sebagian transaksi lama masih tersimpan dalam tabel audit legacy.</p></div>';
}

/* P7 user enablement is a nonpersistent, role-guided pilot wireframe. */
function trainingCenter(){
 const roleContent={
  admin:["Admin","Kelola users/RBAC, provenance katalog, audit dan laporan.","Cek status data katalog|Kelola user sesuai role|Ekspor laporan dengan akses sesuai wewenang"],
  sales:["Sales","Buat inquiry anonim, cocokkan kebutuhan bilingual, baca insight Top-5.","Konfirmasi flavor dan form|Buat inquiry dan jalankan BM25 satu kali|Teruskan hasil untuk review Technical"],
  technical:["Technical","Validasi kecocokan kandidat memakai sumber bukti dan label relevansi 0–3.","Periksa TDS/CoA dan atribut UNKNOWN|Nilai kandidat 0–3 dengan alasan|Pisahkan review UAT dari gold label penelitian"],
  manager:["Manager Operasional","Setujui rekomendasi hanya setelah validasi Technical grade-3 ACCEPT.","Periksa review Technical terbaru|Putuskan APPROVE/RETURN|Periksa audit dan keterbatasan AI"],
  gudang:["Gudang","Kelola informasi katalog/stok tanpa mengakses inquiry pelanggan.","Periksa status UNKNOWN stock|Siapkan bukti stock opname sebelum ubah stok|Hindari akses inquiry sesuai RBAC"]
 };
 const here=roleContent[me.role]||roleContent.sales;
 const learning=["Orientasi & pre-test","Microlearning per role","Praktik workflow end-to-end","Post-test & SUS","Evaluasi adopsi & backlog"];
 const flow=learning.map((s,i)=>'<div class="card" style="border-top:3px solid #2764bf"><div class="eyebrow">TAHAP '+(i+1)+'</div><h3 style="margin-top:10px">'+escapeHtml(s)+'</h3><p class="note">Instrumen dan bukti hasil perlu dikumpulkan; belum terukur.</p></div>').join("");
 const roleRows=Object.values(roleContent).map((r,i)=>'<tr><td>'+String(i+1)+'</td><td>'+escapeHtml(r[0])+'</td><td>'+escapeHtml(r[1])+'</td></tr>').join("");
 const roleSteps=here[2].split("|").map(x=>'<li>'+escapeHtml(x)+'</li>').join("");
 $("view").innerHTML=headline("P7 / USER ENABLEMENT","Learning & Adoption Center","Prototipe learning journey lima role untuk Capstone. Assessment dan analytics di halaman ini belum merekam peserta.")+
 '<div class="warning"><b>SCIENTIFIC GATE:</b> AI-01 online rule-based, AI-02 online BM25; neural MiniLM+RRF offline synthetic lab. AI-03 bundling dan AI-04 forecast belum terverifikasi dari invoice; belum ada akurasi independent Technical.</div>'+
 '<div class="grid two"><div class="card"><div class="eyebrow">ROLE-ADAPTIVE LEARNING</div><h2>'+escapeHtml(here[0])+'</h2><p class="sub">'+escapeHtml(here[1])+'</p><ol>'+roleSteps+'</ol><span class="tag unknown">Panduan role · Bukan bukti kompetensi</span></div>'+
 '<div class="card"><h2>Learning Analytics — KPI Rancangan</h2><div class="tablewrap"><table><tr><th>KPI</th><th>Sumber</th><th>Status</th></tr>'+
 '<tr><td>Knowledge gain</td><td>Post minus pre-test</td><td>Belum ada</td></tr><tr><td>Task success</td><td>UAT tugas per role</td><td>Rancangan P7</td></tr><tr><td>Time-to-shortlist</td><td>Pengukuran manual vs AI</td><td>Belum diukur</td></tr><tr><td>SUS</td><td>Kuesioner usability</td><td>Belum ada</td></tr><tr><td>Adoption</td><td>Pengguna aktif/peserta pilot</td><td>Belum ada</td></tr></table></div></div></div>'+
 '<div class="toolbar"><h2>Learning Journey · Lima Tahap</h2><span class="tag">WIREFRAME, BUKAN LMS PRODUKSI</span></div><div class="grid">'+flow+'</div>'+
 '<div class="grid two"><div class="card"><h2>Formative Quiz (lokal saja)</h2><p class="note">Jawaban tidak dikirim atau disimpan ke server.</p><form id="p7quiz">'+
 '<label>Skor BM25 berarti probabilitas kecocokan produk?</label><select name="q1" required><option value="">Pilih</option><option value="a">Ya</option><option value="b">Tidak</option></select>'+
 '<label>Stock UNKNOWN boleh diubah menjadi 0 tanpa stock opname?</label><select name="q2" required><option value="">Pilih</option><option value="a">Ya</option><option value="b">Tidak</option></select>'+
 '<label>Hasil UAT otomatis menjadi gold label penelitian?</label><select name="q3" required><option value="">Pilih</option><option value="a">Ya</option><option value="b">Tidak</option></select>'+
 '<button class="btn" type="submit">Periksa jawaban</button></form><p class="note" id="p7score" aria-live="polite"></p></div>'+
 '<div class="card"><h2>Role Journey & Research Boundary</h2><p class="sub">Customer (eksternal) → Sales → AI-01/AI-02 BM25 → Technical review 0–3 → Manager approval → pelaporan dan dukungan Gudang.</p><div class="tablewrap"><table><tr><th>#</th><th>Role</th><th>Hasil belajar</th></tr>'+roleRows+'</table></div><p class="note">Data latihan harus sintetis atau anonim dengan izin. Jangan gunakan hasil kuis sebagai gold label AI-02.</p></div></div>';
 const form=$("p7quiz");
 form.onsubmit=e=>{e.preventDefault();const f=new FormData(form);const score=Number(f.get("q1")==="b")+Number(f.get("q2")==="b")+Number(f.get("q3")==="b");$("p7score").textContent="Skor latihan di browser: "+score+"/3 — bukan hasil pre/post-test resmi.";};
}

async function users(){
 let users=await api("/v1/users");
 $("view").innerHTML=headline("ADMIN / ACCESS CONTROL","User Management","Kelola akun internal lima role. Data bisa persisten setelah Neon dihubungkan dan diverifikasi.")+
 '<div class="grid two"><div class="card"><h2>Buat Akun Internal</h2><form id="newuser" autocomplete="off"><label>Nama</label><input name="name" minlength="2" autocomplete="off" required><label>Email</label><input name="email" type="email" autocomplete="off" required><label>Password (minimal 12 karakter)</label><input name="password" type="password" autocomplete="new-password" minlength="12" required><label>Role</label><select name="role"><option value="sales">Sales</option><option value="technical">Technical</option><option value="manager">Manager Operasional</option><option value="gudang">Gudang</option><option value="admin">Admin</option></select><div class="form-actions"><button class="btn">Buat User</button></div></form></div><div class="card"><h2>Registered Users</h2><div class="tablewrap"><table><tr><th>Name</th><th>Email</th><th>Role</th></tr>'+users.map(x=>'<tr><td>'+escapeHtml(x.name)+'</td><td>'+escapeHtml(x.email)+'</td><td><span class="tag">'+escapeHtml(x.role)+'</span></td></tr>').join("")+'</table></div></div></div>';
 $("newuser").onsubmit=async e=>{e.preventDefault();try{let data=Object.fromEntries(new FormData(e.target));await api("/v1/users","POST",data);toast("Akun baru dibuat");await users()}catch(e){fail(e)}};
}
// Read-only periodic revalidation while the operator is active. Do not replace
// unsaved forms or keep an actually idle server session alive.
setInterval(()=>{
 if(token && page==="inquiries" && document.visibilityState==="visible"
    && Date.now()-lastUserActivity<90000 && !document.getElementById("actionOverlay")
    && !document.getElementById("idleNotice")
    && !document.querySelector("#newinq textarea:focus")
    && !document.querySelector("#newinq input:focus")
    && !document.querySelector("#newinq select:focus")
    && !(document.querySelector("#newinq textarea")?.value||"").trim())
   inquiries().catch(()=>{});
},45000);
if(token)enter();else loginScreen();
</script></body></html>"""
