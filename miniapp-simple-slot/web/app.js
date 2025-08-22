// Simple client that talks to FastAPI backend without Stars
const tg = window.Telegram?.WebApp;
const API_BASE = "http://127.0.0.1:8000"; // Ubah jika backend beda host/port

const elPoints = document.getElementById("points");
const elHint = document.getElementById("hint");
const r1 = document.getElementById("r1");
const r2 = document.getElementById("r2");
const r3 = document.getElementById("r3");
const btnSpin = document.getElementById("btnSpin");
const btnRefill = document.getElementById("btnRefill");

function setReels(a,b,c){ r1.textContent = a; r2.textContent = b; r3.textContent = c; }
function animReels(){ [r1,r2,r3].forEach(e => { e.classList.remove('spin'); void e.offsetWidth; e.classList.add('spin');}); }
function show(msg){ if(tg?.showToast) tg.showToast(msg); else alert(msg); }

async function api(path, body){
  const res = await fetch(`${API_BASE}${path}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ ...body, initData: tg?.initData || null })
  });
  if(!res.ok){ throw new Error(await res.text()); }
  return res.json();
}

async function loadState(){
  const data = await api('/api/state', {});
  elPoints.textContent = data.points;
}

async function spin(){
  btnSpin.disabled = true;
  try {
    const data = await api('/api/spin', {});
    animReels();
    setTimeout(()=>{ setReels(data.reels[0], data.reels[1], data.reels[2]); }, 120);
    elPoints.textContent = data.points;
    if(data.win > 0){ show(`Menang +${data.win} poin! 🎉`); elHint.textContent = data.message; }
    else if(data.message){ elHint.textContent = data.message; }
  } catch(e){ show(e.message); }
  finally { btnSpin.disabled = false; }
}

async function refill(){
  try {
    const data = await api('/api/refill_demo', {});
    elPoints.textContent = data.points;
    show('+50 poin (demo)');
  } catch(e){ show(e.message); }
}

btnSpin.addEventListener('click', spin);
btnRefill.addEventListener('click', refill);

(function init(){
  if(tg){ tg.expand(); tg.setHeaderColor("#0f1223"); tg.setBackgroundColor("#0f1223"); }
  loadState();
})();
