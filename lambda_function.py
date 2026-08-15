import json
import os
import requests
from datetime import date, datetime, timedelta
import database_dynamo as db

TELEGRAM_API = f"https://api.telegram.org/bot{os.environ.get('BOT_TOKEN', '')}"
SEP = '━━━━━━━━━━━━━━━━━━━━━━━━━━'

# ─────────────────────────────────────────────
# MINI APP HTML (inline - no external file needed)
# ─────────────────────────────────────────────

def get_webapp_html():
    return """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">
<title>Sanjeev's OS</title>
<script src="https://telegram.org/js/telegram-web-app.js"></script>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap" rel="stylesheet">
<style>
:root{
  --bg:#070b14;
  --surface:#0e1420;
  --surface2:#151c2c;
  --border:rgba(255,255,255,.06);
  --cyan:#22d3ee;
  --indigo:#818cf8;
  --emerald:#34d399;
  --rose:#fb7185;
  --amber:#fbbf24;
  --text:#e2e8f0;
  --muted:#64748b;
}
*{margin:0;padding:0;box-sizing:border-box;-webkit-tap-highlight-color:transparent}
html,body{background:var(--bg);color:var(--text);font-family:'Inter',sans-serif;min-height:100vh;overflow-x:hidden}

/* HEADER */
.hdr{padding:20px 20px 0;display:flex;align-items:center;justify-content:space-between}
.hdr-name{font-size:22px;font-weight:800;background:linear-gradient(135deg,var(--cyan),var(--indigo));-webkit-background-clip:text;-webkit-text-fill-color:transparent}
.hdr-date{font-size:12px;color:var(--muted);margin-top:2px}
.hdr-right{text-align:right}
.greeting{font-size:12px;color:var(--muted)}

/* HERO RING */
.hero{display:flex;flex-direction:column;align-items:center;padding:28px 20px 20px}
.ring-wrap{position:relative;width:140px;height:140px}
.ring-svg{transform:rotate(-90deg)}
.ring-bg{fill:none;stroke:var(--surface2);stroke-width:12}
.ring-fg{fill:none;stroke-width:12;stroke-linecap:round;stroke:url(#grad);transition:stroke-dashoffset .8s cubic-bezier(.4,0,.2,1)}
.ring-text{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center}
.ring-pct{font-size:32px;font-weight:800;background:linear-gradient(135deg,var(--cyan),var(--indigo));-webkit-background-clip:text;-webkit-text-fill-color:transparent}
.ring-lbl{font-size:11px;color:var(--muted);margin-top:2px}

/* STATS ROW */
.stats{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;padding:0 16px 16px}
.stat{background:var(--surface);border:1px solid var(--border);border-radius:14px;padding:14px 10px;text-align:center}
.stat-n{font-size:24px;font-weight:700}
.stat-l{font-size:10px;color:var(--muted);margin-top:3px;text-transform:uppercase;letter-spacing:.5px}
.cyan{color:var(--cyan)}
.emerald{color:var(--emerald)}
.rose{color:var(--rose)}
.amber{color:var(--amber)}
.indigo{color:var(--indigo)}

/* TABS */
.tabs-wrap{padding:0 16px 12px;overflow-x:auto;scrollbar-width:none}
.tabs-wrap::-webkit-scrollbar{display:none}
.tabs{display:flex;gap:8px;width:max-content}
.tab{padding:8px 18px;border-radius:99px;font-size:13px;font-weight:600;border:1.5px solid var(--border);background:var(--surface);color:var(--muted);cursor:pointer;transition:all .2s;white-space:nowrap}
.tab.active{background:linear-gradient(135deg,#0f2040,#1a1050);border-color:var(--indigo);color:#fff}

/* SECTIONS */
.section{padding:0 16px 16px}
.sec-card{background:var(--surface);border:1px solid var(--border);border-radius:18px;overflow:hidden;margin-bottom:12px}
.sec-hdr{display:flex;align-items:center;justify-content:space-between;padding:16px 18px 12px}
.sec-title{font-size:13px;font-weight:700;display:flex;align-items:center;gap:8px}
.sec-badge{font-size:11px;padding:3px 9px;border-radius:99px;font-weight:600}
.progress-row{padding:0 18px 14px;display:flex;align-items:center;gap:10px}
.pbar{flex:1;height:6px;background:var(--bg);border-radius:99px;overflow:hidden}
.pbar-fill{height:100%;border-radius:99px;transition:width .8s ease}
.pbar-pct{font-size:12px;font-weight:600;min-width:32px;text-align:right}

/* TASK ITEMS */
.task{display:flex;align-items:center;gap:12px;padding:13px 18px;border-top:1px solid var(--border);transition:all .15s}
.task:active{background:var(--surface2)}
.task.moving{background:rgba(34,211,238,0.1)!important;box-shadow:inset 4px 0 0 var(--cyan)}
.task-icon{width:32px;height:32px;border-radius:10px;display:flex;align-items:center;justify-content:center;font-size:15px;flex-shrink:0}
.task-body{flex:1;min-width:0}
.task-title{font-size:13px;font-weight:500;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.task-sub{font-size:11px;color:var(--muted);margin-top:2px}
.task-right{display:flex;flex-direction:column;align-items:flex-end;gap:4px;flex-shrink:0}
.task-pct{font-size:11px;font-weight:700}
.mini-bar{width:40px;height:4px;background:var(--bg);border-radius:99px;overflow:hidden}
.mini-fill{height:100%;border-radius:99px}

/* NOTE ITEMS */
.note{display:flex;align-items:flex-start;gap:12px;padding:13px 18px;border-top:1px solid var(--border)}
.note-icon{font-size:16px;margin-top:1px}
.note-text{font-size:13px;color:#94a3b8;line-height:1.5}

/* OVERDUE */
.overdue-badge{display:inline-flex;align-items:center;gap:4px;background:rgba(251,113,133,.12);color:var(--rose);border-radius:6px;padding:2px 7px;font-size:10px;font-weight:700}
.empty{text-align:center;padding:30px;color:var(--muted);font-size:13px}
.loading-wrap{display:flex;flex-direction:column;align-items:center;justify-content:center;min-height:60vh;gap:12px}
.spinner{width:40px;height:40px;border:3px solid var(--surface2);border-top-color:var(--cyan);border-radius:50%;animation:spin .8s linear infinite}
@keyframes spin{to{transform:rotate(360deg)}}

/* BOTTOM REFRESH */
.bottom{padding:8px 16px 32px}
.btn{width:100%;padding:15px;background:linear-gradient(135deg,#0d1f40,#1a0d40);border:1.5px solid var(--indigo);border-radius:14px;color:#fff;font-family:'Inter',sans-serif;font-size:14px;font-weight:700;cursor:pointer;letter-spacing:.3px;transition:opacity .2s}
.btn:active{opacity:.7}

/* FAB & MODAL */
.fab{position:fixed;bottom:24px;right:24px;width:56px;height:56px;border-radius:50%;background:linear-gradient(135deg,var(--cyan),var(--indigo));color:#fff;display:flex;align-items:center;justify-content:center;font-size:28px;box-shadow:0 8px 24px rgba(34,211,238,.3);cursor:pointer;z-index:100;transition:transform .2s}
.fab:active{transform:scale(.92)}
.modal-overlay{position:fixed;inset:0;background:rgba(0,0,0,.7);backdrop-filter:blur(4px);z-index:200;display:flex;align-items:flex-end;opacity:0;pointer-events:none;transition:opacity .3s}
.modal-overlay.open{opacity:1;pointer-events:auto}
.modal{width:100%;background:var(--surface);border-top:1px solid var(--border);border-radius:24px 24px 0 0;padding:24px 20px;transform:translateY(100%);transition:transform .3s cubic-bezier(.4,0,.2,1)}
.modal-overlay.open .modal{transform:translateY(0)}
.m-title{font-size:18px;font-weight:700;margin-bottom:16px}
.m-input{width:100%;background:var(--bg);border:1px solid var(--border);border-radius:12px;padding:14px;color:var(--text);font-family:inherit;font-size:14px;margin-bottom:12px;outline:none}
.m-input:focus{border-color:var(--indigo)}
.m-row{display:flex;gap:10px;margin-bottom:20px}
.m-row > *{flex:1}

.m-tabs{display:flex;background:var(--bg);border-radius:12px;padding:4px;margin-bottom:16px}
.m-tab{flex:1;text-align:center;padding:10px;font-size:13px;font-weight:600;border-radius:8px;cursor:pointer;color:var(--muted);transition:all .2s}
.m-tab.active{background:var(--surface);color:var(--text);box-shadow:0 2px 8px rgba(0,0,0,.2)}
.task-icon:active, .note-icon:active{transform:scale(0.8)}

/* HIDE UTIL */
.hidden{display:none!important}
</style>
</head>
<body>

<div id="app" class="hidden">
  <div class="hdr">
    <div>
      <div class="hdr-name">⚡ Sanjeev's OS</div>
      <div class="hdr-date" id="date-str"></div>
    </div>
    <div class="hdr-right">
      <div class="greeting" id="greeting"></div>
    </div>
  </div>

  <div class="hero">
    <div class="ring-wrap">
      <svg class="ring-svg" width="140" height="140" viewBox="0 0 140 140">
        <defs>
          <linearGradient id="grad" x1="0%" y1="0%" x2="100%" y2="0%">
            <stop offset="0%" stop-color="#22d3ee"/>
            <stop offset="100%" stop-color="#818cf8"/>
          </linearGradient>
        </defs>
        <circle class="ring-bg" cx="70" cy="70" r="58"/>
        <circle class="ring-fg" id="ring" cx="70" cy="70" r="58" stroke-dasharray="364.4" stroke-dashoffset="364.4"/>
      </svg>
      <div class="ring-text">
        <div class="ring-pct" id="ring-pct">0%</div>
        <div class="ring-lbl">Complete</div>
      </div>
    </div>
  </div>

  <div class="stats">
    <div class="stat"><div class="stat-n cyan" id="s-today">0</div><div class="stat-l">Pending</div></div>
    <div class="stat"><div class="stat-n rose" id="s-overdue">0</div><div class="stat-l">Overdue</div></div>
    <div class="stat"><div class="stat-n emerald" id="s-done">0</div><div class="stat-l">Done</div></div>
  </div>

  <div class="tabs-wrap">
    <div class="tabs">
      <div class="tab active" onclick="showTab('pending')">📋 Pending</div>
      <div class="tab sortable-tab" data-cat="projects" onclick="showTab('projects')">📂 Projects</div>
      <div class="tab sortable-tab" data-cat="studies" onclick="showTab('studies')">📚 Studies</div>
      <div class="tab sortable-tab" data-cat="labs" onclick="showTab('labs')">🧪 Labs</div>
      <div class="tab sortable-tab" data-cat="general" onclick="showTab('general')">✅ General</div>
      <div class="tab" onclick="showTab('containers')">📦 Containers</div>
      <div class="tab" onclick="showTab('notes')">📝 Notes</div>
    </div>
  </div>

  <div class="section" id="content"></div>

  <div class="bottom" style="display:flex;gap:10px;">
    <button class="btn" style="flex:1" onclick="loadData()">🔄 Refresh</button>
    <button class="btn" style="flex:1;background:var(--surface2);border-color:var(--border);" onclick="resetSort()">📅 Sort by Date</button>
  </div>
</div>

<div class="fab" onclick="openModal()">+</div>

<div class="modal-overlay" id="add-modal" onclick="closeModal(event)">
  <div class="modal" onclick="event.stopPropagation()">
    <div class="m-tabs">
      <div class="m-tab active" id="mtab-task" onclick="setModalTab('task')">📋 Task</div>
      <div class="m-tab" id="mtab-note" onclick="setModalTab('note')">📝 Note</div>
    </div>
    <input type="text" id="task-title" class="m-input" placeholder="What needs to be done?">
    <div id="task-fields">
      <div class="m-row">
        <select id="task-cat" class="m-input" onchange="updateSubjectOptions()">
          <option value="general">✅ General</option>
          <option value="projects">📂 Projects</option>
          <option value="studies">📚 Studies</option>
          <option value="labs">🧪 Labs</option>
        </select>
        <input type="datetime-local" id="task-due" class="m-input">
      </div>
      <input type="hidden" id="task-id-hidden">
      <div id="subject-row" class="m-row" style="display:none">
        <select id="task-subject" class="m-input"></select>
      </div>
      <div id="container-row" class="m-row" style="display:none">
        <select id="task-container" class="m-input"></select>
      </div>
    </div>
    <button class="btn" id="btn-save" onclick="saveItem()">Save Task</button>
  </div>
</div>

<div class="loading-wrap" id="loader">
  <div class="spinner"></div>
  <div style="color:var(--muted);font-size:13px">Loading your OS...</div>
</div>

<svg width="0" height="0">
  <defs>
    <linearGradient id="grad-proj" x1="0%" y1="0%" x2="100%" y2="0%"><stop offset="0%" stop-color="#818cf8"/><stop offset="100%" stop-color="#a78bfa"/></linearGradient>
    <linearGradient id="grad-study" x1="0%" y1="0%" x2="100%" y2="0%"><stop offset="0%" stop-color="#22d3ee"/><stop offset="100%" stop-color="#38bdf8"/></linearGradient>
    <linearGradient id="grad-lab" x1="0%" y1="0%" x2="100%" y2="0%"><stop offset="0%" stop-color="#34d399"/><stop offset="100%" stop-color="#4ade80"/></linearGradient>
    <linearGradient id="grad-gen" x1="0%" y1="0%" x2="100%" y2="0%"><stop offset="0%" stop-color="#fbbf24"/><stop offset="100%" stop-color="#f97316"/></linearGradient>
  </defs>
</svg>

<script>
const tg = window.Telegram?.WebApp;
if(tg){tg.ready();tg.expand();}

const LAMBDA_URL = 'https://kwhhu2dlepvm3rmcgyjruuyq7u0lgzrw.lambda-url.eu-north-1.on.aws/';
const URL_PARAMS = new URLSearchParams(window.location.search);
let DATA = null;
let activeTab = 'pending';

document.getElementById('date-str').textContent = new Date().toLocaleDateString('en-IN',{weekday:'long',day:'numeric',month:'long',year:'numeric'});
const hr = new Date().getHours();
document.getElementById('greeting').textContent = hr<12?'Good Morning ☀️':hr<17?'Good Afternoon 🌤️':hr<20?'Good Evening 🌆':'Good Night 🌙';

function getChatId(){
  // Primary: read from URL param (passed by /app command)
  const fromUrl = URL_PARAMS.get('cid');
  if(fromUrl) return fromUrl;
  // Fallback: Telegram WebApp initData
  if(tg&&tg.initDataUnsafe&&tg.initDataUnsafe.user) return tg.initDataUnsafe.user.id;
  return null;
}

let movingTaskId = null;

function toggleMoveMode(e, taskId) {
    if (e) e.stopPropagation();
    if (movingTaskId === taskId) {
        movingTaskId = null;
    } else {
        movingTaskId = taskId;
    }
    renderAll();
}

async function handleTaskTap(e, targetTaskId) {
    if (movingTaskId) {
        if (e) e.stopPropagation();
        if (movingTaskId === targetTaskId) {
            movingTaskId = null;
            renderAll();
            return;
        }
        
        // Calculate new order
        const pendingNodes = Array.from(document.querySelectorAll('#content .task[data-id]'));
        let taskIds = pendingNodes.map(node => parseInt(node.dataset.id)).filter(id => !isNaN(id));
        
        // Remove movingTaskId from its current position
        taskIds = taskIds.filter(id => id !== movingTaskId);
        
        // Insert movingTaskId BEFORE targetTaskId
        const targetIndex = taskIds.indexOf(targetTaskId);
        if (targetIndex !== -1) {
            taskIds.splice(targetIndex, 0, movingTaskId);
        } else {
            taskIds.push(movingTaskId);
        }
        
        const movedId = movingTaskId;
        movingTaskId = null;
        
        document.getElementById('app').classList.add('hidden');
        document.getElementById('loader').classList.remove('hidden');
        try {
            await fetchApi('update_order', { chat_id: getChatId(), task_ids: taskIds });
            await loadData();
        } catch(err) {
            alert("Error moving task: " + err.message);
            loadData();
        }
    } else {
        editTask(targetTaskId);
    }
}

async function handleCategoryTap(category) {
    if (!movingTaskId) return;
    const movedId = movingTaskId;
    movingTaskId = null;
    
    document.getElementById('app').classList.add('hidden');
    document.getElementById('loader').classList.remove('hidden');
    try {
        await fetchApi('update_task', { chat_id: getChatId(), task_id: movedId, category: category });
        await loadData();
    } catch(err) {
        alert("Error moving task: " + err.message);
        loadData();
    }
}

async function resetSort() {
    if(!confirm('Reset all manual sorting and sort strictly by due date?')) return;
    document.getElementById('app').classList.add('hidden');
    document.getElementById('loader').classList.remove('hidden');
    try {
        await fetchApi('reset_sort', { chat_id: getChatId() });
        await loadData();
    } catch(err) {
        alert("Error resetting sort: " + err.message);
        loadData();
    }
}

async function loadData(){
  const chatId = getChatId();
  if(!chatId){
    document.getElementById('loader').innerHTML='<div style="padding:40px;text-align:center;color:var(--muted)">🔒 Open via /app in Telegram</div>';
    return;
  }
  try{
    const res = await fetch(LAMBDA_URL+'?action=widget&chat_id='+chatId);
    if(!res.ok) throw new Error('HTTP '+res.status);
    DATA = await res.json();
    renderAll();
    document.getElementById('loader').classList.add('hidden');
    document.getElementById('app').classList.remove('hidden');
  }catch(e){
    document.getElementById('loader').innerHTML='<div style="padding:40px;text-align:center"><div style="color:var(--rose);font-size:14px">⚠️ Failed: '+e.message+'</div><br><button class="btn" style="width:auto;padding:10px 24px" onclick="loadData()">🔄 Retry</button></div>';
  }
}

function renderAll(){
  const d = DATA;
  // Ring
  const pct = d.overall_pct||0;
  const circ = 364.4;
  document.getElementById('ring').style.strokeDashoffset = circ-(circ*pct/100);
  document.getElementById('ring-pct').textContent = pct+'%';
  // Stats
  document.getElementById('s-today').textContent = d.pending_count||0;
  const todayDateStr = new Date().toISOString().slice(0,10);
  const overdue_count = (d.pending_tasks||[]).filter(t => t.due_date && t.due_date.slice(0,10) < todayDateStr).length;
  document.getElementById('s-overdue').textContent = overdue_count;
  document.getElementById('s-done').textContent = d.completed||0;
  // Tabs
  showTab(activeTab);
}

function openModal(){ document.getElementById('add-modal').classList.add('open'); }
function closeModal(e){ if(!e || e.target.id==='add-modal') document.getElementById('add-modal').classList.remove('open'); }

let modalMode = 'task';
function setModalTab(mode){
  modalMode = mode;
  document.getElementById('mtab-task').classList.toggle('active', mode==='task');
  document.getElementById('mtab-note').classList.toggle('active', mode==='note');
  document.getElementById('task-fields').style.display = mode==='task' || mode==='edit_task' ? 'block' : 'none';
  document.getElementById('task-title').placeholder = mode==='task' || mode==='edit_task' ? 'What needs to be done?' : 'Write your note here...';
  
  if (mode === 'task') document.getElementById('btn-save').textContent = 'Save Task';
  else if (mode === 'edit_task') document.getElementById('btn-save').textContent = 'Update Task';
  else document.getElementById('btn-save').textContent = 'Save Note';
}

const STUDY_SUBS = ["BECE406E - FBSD", "BECE305L - AME", "BECE306L - DCS", "BECE355L - ACC", "BSTS301P - STS", "BECE301L - DSP", "BECE302L - CS"];
const LAB_SUBS = ["BECE301P - DSP", "BECE405E - FBSD", "BECE305P - AME", "BECE306P - DCS"];

function updateSubjectOptions() {
  const cat = document.getElementById('task-cat').value;
  const subRow = document.getElementById('subject-row');
  const subSelect = document.getElementById('task-subject');
  const contRow = document.getElementById('container-row');
  const contSelect = document.getElementById('task-container');
  
  if (cat === 'studies') {
    subSelect.innerHTML = '<option value="">-- Select Subject (Optional) --</option>' + STUDY_SUBS.map(s=>`<option value="${s}">${s}</option>`).join('');
    subRow.style.display = 'flex';
  } else if (cat === 'labs') {
    subSelect.innerHTML = '<option value="">-- Select Lab (Optional) --</option>' + LAB_SUBS.map(s=>`<option value="${s}">${s}</option>`).join('');
    subRow.style.display = 'flex';
  } else {
    subRow.style.display = 'none';
    subSelect.innerHTML = '';
  }

  if (DATA && DATA.containers && DATA.containers.length > 0) {
    const catsContainers = DATA.containers.filter(c => c.category === cat);
    if (catsContainers.length > 0) {
      contSelect.innerHTML = '<option value="">-- Select Container (Optional) --</option>' + catsContainers.map(c=>`<option value="${c.id}">${c.title}</option>`).join('');
      contRow.style.display = 'flex';
    } else {
      contRow.style.display = 'none';
      contSelect.innerHTML = '';
    }
  } else {
    contRow.style.display = 'none';
    contSelect.innerHTML = '';
  }
}

async function fetchApi(action, payload) {
  const res = await fetch(LAMBDA_URL + '?action=' + action, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload)
  });
  if(!res.ok) throw new Error('API Error ' + res.status);
  return await res.json();
}

async function saveItem() {
  const title = document.getElementById('task-title').value.trim();
  const chatId = getChatId();
  if(!title || !chatId) return;

  const btn = document.getElementById('btn-save');
  btn.textContent = 'Saving...';
  btn.style.opacity = '0.5';

  try {
    if (modalMode === 'task' || modalMode === 'edit_task') {
      const cat = document.getElementById('task-cat').value;
      const due = document.getElementById('task-due').value;
      const sub = document.getElementById('task-subject').value;
      const contId = document.getElementById('task-container').value;
      let finalTitle = title;
      if (modalMode === 'task' && (cat === 'studies' || cat === 'labs') && sub) {
        finalTitle = sub + " - " + title;
      }
      let payload = { chat_id: chatId, title: finalTitle, category: cat, due_date: due };
      if (contId) payload.project_id = parseInt(contId);
      else payload.project_id = null;
      
      if (modalMode === 'edit_task') {
        payload.task_id = parseInt(document.getElementById('task-id-hidden').value);
        await fetchApi('update_task', payload);
      } else {
        await fetchApi('add_task', payload);
      }
    } else {
      await fetchApi('add_note', { chat_id: chatId, content: title });
    }
    
    document.getElementById('task-title').value = '';
    document.getElementById('task-due').value = '';
    document.getElementById('task-subject').value = '';
    document.getElementById('task-container').value = '';
    closeModal();
    
    document.getElementById('app').classList.add('hidden');
    document.getElementById('loader').classList.remove('hidden');
    await loadData();
  } catch(e) {
    alert(e.message);
  } finally {
    const m = modalMode;
    btn.textContent = m === 'task' ? 'Save Task' : m === 'edit_task' ? 'Update Task' : 'Save Note';
    btn.style.opacity = '1';
  }
}

function editTask(id) {
  let t = null;
  ['projects', 'studies', 'labs', 'general'].forEach(cat => {
    if(DATA.categories[cat]) {
      const found = DATA.categories[cat].find(x => x.id === id);
      if(found) t = found;
    }
  });
  if(!t) return;
  
  modalMode = 'edit_task';
  document.getElementById('mtab-task').classList.add('active');
  document.getElementById('mtab-note').classList.remove('active');
  document.getElementById('task-fields').style.display = 'block';
  
  document.getElementById('task-id-hidden').value = t.id;
  document.getElementById('task-title').value = t.title;
  document.getElementById('task-cat').value = t.category || 'general';
  updateSubjectOptions();
  document.getElementById('task-container').value = t.project_id || '';
  document.getElementById('task-due').value = t.due_date || '';
  
  document.getElementById('btn-save').textContent = 'Update Task';
  openModal();
}

async function completeTask(id) {
  if(!confirm('Mark this task as completed?')) return;
  document.getElementById('app').classList.add('hidden');
  document.getElementById('loader').classList.remove('hidden');
  try {
    await fetchApi('complete_task', { chat_id: getChatId(), task_id: id });
    await loadData();
  } catch(e) { alert(e.message); loadData(); }
}

async function deleteNote(id) {
  if(!confirm('Delete this note?')) return;
  document.getElementById('app').classList.add('hidden');
  document.getElementById('loader').classList.remove('hidden');
  try {
    await fetchApi('delete_note', { chat_id: getChatId(), note_id: id });
    await loadData();
  } catch(e) { alert(e.message); loadData(); }
}

async function deleteTask(id) {
  if(!confirm('Delete this task?')) return;
  document.getElementById('app').classList.add('hidden');
  document.getElementById('loader').classList.remove('hidden');
  try {
    await fetchApi('delete_task', { chat_id: getChatId(), task_id: id });
    await loadData();
  } catch(e) { alert(e.message); loadData(); }
}

async function deleteContainer(id) {
  if(!confirm('Delete this container and ALL tasks inside it?')) return;
  document.getElementById('app').classList.add('hidden');
  document.getElementById('loader').classList.remove('hidden');
  try {
    await fetchApi('delete_container', { chat_id: getChatId(), proj_id: id });
    await loadData();
  } catch(e) { alert(e.message); loadData(); }
}

function showTab(tab){
  if (movingTaskId && ['projects', 'studies', 'labs', 'general'].includes(tab)) {
      handleCategoryTap(tab);
      return;
  }
  
  activeTab = tab;
  document.querySelectorAll('.tab').forEach(t=>t.classList.remove('active'));
  document.querySelectorAll('.tab').forEach(t=>{if(t.textContent.toLowerCase().includes(tab.slice(0,4))) t.classList.add('active')});
  const d = DATA;
  const el = document.getElementById('content');
  if(!d){el.innerHTML='';return;}

  if(tab==='pending') el.innerHTML = renderPendingTab(d);
  else if(tab==='projects') el.innerHTML = renderCatTab(d,'projects','📂','Projects','url(#grad-proj)','indigo');
  else if(tab==='studies') el.innerHTML = renderCatTab(d,'studies','📚','Studies','url(#grad-study)','cyan');
  else if(tab==='labs') el.innerHTML = renderCatTab(d,'labs','🧪','Labs','url(#grad-lab)','emerald');
  else if(tab==='general') el.innerHTML = renderCatTab(d,'general','✅','General','url(#grad-gen)','amber');
  else if(tab==='containers') el.innerHTML = renderContainersTab(d);
  else if(tab==='notes') el.innerHTML = renderNotesTab(d);
}

async function loadDataSilent(){
    try {
        const res = await fetch(LAMBDA_URL+'?action=widget&chat_id='+getChatId());
        if(res.ok) DATA = await res.json();
    } catch(e) {}
}

function renderPendingTab(d){
  const pending = d.pending_tasks||[];
  const today = new Date().toISOString().slice(0,10);
  
  const overdue = pending.filter(t => {
      const dt = t.due_date ? t.due_date.slice(0,10) : null;
      return dt && dt < today;
  });
  const notOverdue = pending.filter(t => {
      const dt = t.due_date ? t.due_date.slice(0,10) : null;
      return !dt || dt >= today;
  });

  let html = '';
  if(overdue.length){
    html += `<div class="sec-card"><div class="sec-hdr"><div class="sec-title" style="color:var(--rose)">🔴 Overdue <span class="sec-badge" style="background:rgba(251,113,133,.15);color:var(--rose)">${overdue.length}</span></div></div>`;
    html += overdue.map(t=>taskRow(t,'rose')).join('')+'</div>';
  }
  html += `<div class="sec-card"><div class="sec-hdr"><div class="sec-title" style="color:var(--cyan)">📋 All Pending Tasks <span class="sec-badge" style="background:rgba(34,211,238,.12);color:var(--cyan)">${notOverdue.length}</span></div></div>`;
  html += notOverdue.length ? notOverdue.map(t=>taskRow(t,'cyan')).join('') : '<div class="empty">✅ All caught up!</div>';
  html += '</div>';
  return html;
}

function renderCatTab(d,cat,icon,name,grad,cls){
  const tasks = (d.categories&&d.categories[cat])||[];
  const pct = (d.cat_pct&&d.cat_pct[cat])||0;
  const pending = tasks.filter(t=>t.status!=='completed');
  const done = tasks.filter(t=>t.status==='completed');
  const conts = (d.containers||[]).filter(c=>c.category===cat);
  
  let html = `<div class="sec-card">
    <div class="sec-hdr">
      <div class="sec-title" style="color:var(--${cls})">${icon} ${name}</div>
      <span class="sec-badge" style="background:rgba(255,255,255,.05);color:var(--muted)">${done.length}/${tasks.length}</span>
    </div>
    <div class="progress-row">
      <div class="pbar"><div class="pbar-fill" style="width:${pct}%;background:${grad}"></div></div>
      <div class="pbar-pct" style="color:var(--${cls})">${pct}%</div>
    </div>`;

  for (const c of conts) {
      html += `<div style="margin:10px 0;padding:6px;background:rgba(255,255,255,0.03);border-radius:8px">
        <div style="font-weight:600;font-size:12px;color:var(--muted);margin-bottom:6px;display:flex;justify-content:space-between;align-items:center;padding:0 4px">
          <span>📦 ${escHtml(c.title)}</span>
          <span style="cursor:pointer;font-size:13px" onclick="deleteContainer(${c.id})" title="Delete Container">🗑️</span>
        </div>`;
      const cTasks = pending.filter(t=>t.project_id === c.id);
      if (cTasks.length) {
          html += `<div class="sortable-list">` + cTasks.map(t=>taskRow(t,cls)).join('') + `</div>`;
      } else {
          html += `<div style="font-size:12px;color:var(--muted);padding-left:12px;padding-bottom:6px">(Empty container)</div>`;
      }
      html += `</div>`;
  }

  const standalone = pending.filter(t=>!t.project_id);
  if (standalone.length) {
      html += `<div class="sortable-list">` + standalone.map(t=>taskRow(t,cls)).join('') + `</div>`;
  } else if (!conts.length && !pending.length) {
      html += '<div class="empty">🎉 All done!</div>';
  }

  if (done.length) {
      html += `<div style="padding:10px 18px 4px;font-size:11px;color:var(--muted);text-transform:uppercase;letter-spacing:.5px">Completed (${done.length})</div>`+done.map(t=>taskRowDone(t)).join('');
  }
  
  html += `</div>`;
  return html;
}

function renderNotesTab(d){
  const notes = d.notes||[];
  if(!notes.length) return '<div class="sec-card"><div class="empty">📝 No notes yet. Tap + to add one.</div></div>';
  return `<div class="sec-card">${notes.map(n=>`
    <div class="note">
      <div class="note-icon">📌</div>
      <div class="note-text">${escHtml(n.content)}</div>
      <div style="cursor:pointer;font-size:14px;margin-left:8px;padding:4px" onclick="deleteNote(${n.id})" title="Delete Note">🗑️</div>
    </div>`).join('')}</div>`;
}

function renderContainersTab(d){
  const containers = d.containers||[];
  if(!containers.length) return '<div class="sec-card"><div class="empty">📦 No containers yet. Use /addcontainer in the bot.</div></div>';
  return containers.map(c=>`<div class="sec-card">
    <div class="sec-hdr">
      <div class="sec-title" style="color:var(--indigo)">📦 ${escHtml(c.title)} <span style="font-size:10px;color:var(--muted)">[ID:${c.id}]</span></div>
      <div style="cursor:pointer;font-size:14px;padding:4px" onclick="deleteContainer(${c.id})" title="Delete Container">🗑️</div>
    </div>
    <div class="progress-row">
      <div class="pbar"><div class="pbar-fill" style="width:${c.progress}%;background:url(#grad-proj)"></div></div>
      <div class="pbar-pct" style="color:var(--indigo)">${c.progress}%</div>
    </div>
  </div>`).join('');
}

function taskRow(t,cls){
  const pct=t.progress||0;
  const dispDue = t.due_date ? t.due_date.replace('T',' ') : '';
  const due=dispDue?`<span class="overdue-badge">${dispDue}</span>`:'<span style="color:var(--muted);font-size:11px">No due date</span>';
  
  let cName = '';
  if(t.project_id && DATA && DATA.containers) {
      const c = DATA.containers.find(x => x.id === t.project_id);
      if(c) cName = `<span style="font-size:10px;background:rgba(255,255,255,0.08);color:var(--muted);padding:2px 5px;border-radius:4px;margin-right:6px;">📦 ${escHtml(c.title)}</span>`;
  }
  let catName = t.category ? `<span style="font-size:10px;background:rgba(255,255,255,0.08);color:var(--muted);padding:2px 5px;border-radius:4px;margin-right:6px;text-transform:capitalize;">${escHtml(t.category)}</span>` : '';
  
  const isMoving = movingTaskId === t.id ? ' moving' : '';
  
  return `<div class="task${isMoving}" data-id="${t.id}">
    <div class="drag-handle" onclick="toggleMoveMode(event, ${t.id})" style="cursor:pointer;padding:0 8px 0 2px;color:var(--muted);font-size:20px;user-select:none">≡</div>
    <div class="task-icon" style="background:var(--surface2);cursor:pointer;user-select:none" onclick="completeTask(${t.id})" title="Mark Complete">${statusIcon(t)}</div>
    <div class="task-body" onclick="handleTaskTap(event, ${t.id})" style="cursor:pointer" title="Edit Task">
      <div class="task-title">${escHtml(t.title)}</div>
      <div class="task-sub" style="margin-top:4px;display:flex;flex-wrap:wrap;align-items:center;gap:2px;">${catName}${cName}${due}</div>
    </div>
    <div class="task-right">
      <div class="task-pct" style="color:var(--${cls})">${pct}%</div>
      <div class="mini-bar"><div class="mini-fill" style="width:${pct}%;background:var(--${cls})"></div></div>
      <div style="cursor:pointer;font-size:14px;margin-left:8px;padding:4px" onclick="deleteTask(${t.id})" title="Delete Task">🗑️</div>
    </div>
  </div>`;
}

function taskRowDone(t){
  return `<div class="task" data-id="${t.id}" style="opacity:.45">
    <div class="task-icon" style="background:rgba(52,211,153,.08);margin-left:24px">✅</div>
    <div class="task-body"><div class="task-title" style="text-decoration:line-through">${escHtml(t.title)}</div></div>
    <div class="task-pct" style="color:var(--emerald);font-size:11px;font-weight:700">Done</div>
    <div style="cursor:pointer;font-size:14px;margin-left:8px;padding:4px" onclick="deleteTask(${t.id})" title="Delete Task">🗑️</div>
  </div>`;
}

function statusIcon(t){
  if(t.status==='completed') return '✅';
  if(t.status==='in_progress') return '🔄';
  const today=new Date().toISOString().slice(0,10);
  // due_date may be 'YYYY-MM-DD' or 'YYYY-MM-DDTHH:MM' — compare only the date part
  const dueDatePart = t.due_date ? t.due_date.slice(0,10) : null;
  if(dueDatePart && dueDatePart<today) return '🔴';
  if(dueDatePart && dueDatePart===today) return '🟡';
  return '⚪';
}

function escHtml(s){return String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');}

loadData();
</script>
</body>
</html>"""



# ─────────────────────────────────────────────
# TELEGRAM HELPERS
# ─────────────────────────────────────────────

def send_message(chat_id, text, keyboard=None):
    payload = {
        "chat_id": chat_id,
        "text": text,
        "parse_mode": "HTML",
    }
    if keyboard:
        payload["reply_markup"] = keyboard
    else:
        # Always remove any existing keyboard after a response unless a new one is shown
        payload["reply_markup"] = {"remove_keyboard": True}
    requests.post(f"{TELEGRAM_API}/sendMessage", json=payload, timeout=15)

def make_keyboard(buttons, placeholder="Choose an option..."):
    """Create a Telegram Reply Keyboard from a list of button rows."""
    return {
        "keyboard": buttons,
        "resize_keyboard": True,
        "one_time_keyboard": True,
        "input_field_placeholder": placeholder,
    }

def category_keyboard():
    return make_keyboard(
        [["📂 Projects", "📚 Studies"], ["🧪 Labs", "✅ General"]],
        "Pick a category..."
    )

def cancel_keyboard():
    return make_keyboard([["❌ Cancel"]], "Type your answer or cancel...")

def pending_tasks_keyboard(pending, max_items=20):
    buttons = []
    for t in pending[:max_items]:
        title = t.get('title', '')
        if len(title) > 25: title = title[:22] + "..."
        buttons.append([f"{t.get('task_id')} - {title}"])
    buttons.append(["❌ Cancel"])
    return make_keyboard(buttons, "Select a task...")

def pending_notes_keyboard(notes, max_items=20):
    buttons = []
    for n in notes[:max_items]:
        title = n.get('content', '')
        if len(title) > 25: title = title[:22] + "..."
        buttons.append([f"{n.get('note_id')} - {title}"])
    buttons.append(["❌ Cancel"])
    return make_keyboard(buttons, "Select a note...")

# ─────────────────────────────────────────────
# FORMATTING HELPERS
# ─────────────────────────────────────────────

def bar(percent, length=10):
    percent = max(0, min(100, int(percent or 0)))
    filled = round(percent / 100 * length)
    return '█' * filled + '░' * (length - filled)

def status_icon(status, due_date=None):
    if status == 'completed': return '🟢'
    today = date.today().isoformat()
    if due_date:
        if due_date < today: return '⚫'
        if due_date == today: return '🔴'
        if due_date == (date.today() + timedelta(days=1)).isoformat(): return '🟡'
    if status == 'in_progress': return '🟡'
    return '⚪'

def fmt_date(d):
    if not d: return ''
    try:
        # Handle both 'YYYY-MM-DD' and 'YYYY-MM-DDTHH:MM'
        if 'T' in d:
            dt = datetime.strptime(d, '%Y-%m-%dT%H:%M')
            return dt.strftime('%d %b %H:%M')
        return datetime.strptime(d, '%Y-%m-%d').strftime('%d %b')
    except Exception:
        return d.replace('T', ' ')

# Map button labels → category keys
CATEGORY_MAP = {
    '📂 projects': 'projects',
    '📚 studies':  'studies',
    '🧪 labs':     'labs',
    '✅ general':  'general',
}

def parse_category(text):
    return CATEGORY_MAP.get(text.lower().strip(), None)

# ─────────────────────────────────────────────
# INTERACTIVE FLOW HANDLER
# Runs BEFORE command routing if a session exists
# ─────────────────────────────────────────────

def handle_session(chat_id, text, session):
    state = session.get('state', '')
    data  = session.get('session_data', {})

    # ── Allow cancelling at any point ──────────────────────────
    if text.strip().lower() in ('cancel', '❌ cancel', '/cancel'):
        db.clear_session(chat_id)
        send_message(chat_id, "❌ Action cancelled.", keyboard={'remove_keyboard': True})
        return True

    # ══════════════════════════════════════════
    # RESET FLOW
    # ══════════════════════════════════════════
    if state == 'reset:confirm':
        if text.strip() == "⚠️ YES WIPE EVERYTHING":
            db.clear_all_data(chat_id)
            send_message(chat_id, "💥 All data has been wiped. Your OS is now completely blank.", keyboard={'remove_keyboard': True})
        else:
            db.clear_session(chat_id)
            send_message(chat_id, "Phew! Reset cancelled. Your data is safe. 🛡️", keyboard={'remove_keyboard': True})
        return True  # handled

    if state == 'del:enter_id':
        parsed_id = text.split('-')[0].strip()
        if not parsed_id.isdigit():
            send_message(chat_id, "Please tap a task button or enter a numeric ID:", keyboard=cancel_keyboard())
            return True
        task_id = int(parsed_id)
        db.delete_task(chat_id, task_id)
        db.clear_session(chat_id)
        send_message(chat_id, f"🗑️ Task {task_id} deleted successfully.", keyboard={'remove_keyboard': True})
        return True

    # ══════════════════════════════════════════
    # ADD TASK FLOW
    # Step 1: /add → ask category
    # Step 2: category chosen → ask task name
    # Step 3: task name received → save
    # ══════════════════════════════════════════

    if state == 'add:choose_category':
        cat = parse_category(text)
        if not cat:
            send_message(chat_id,
                "Please tap one of the buttons below 👇",
                keyboard=category_keyboard()
            )
            return True
            
        if cat == 'studies':
            db.set_session(chat_id, 'addstudy:choose_subject')
            subjects = [
                ["BECE406E - FBSD"], ["BECE305L - AME"], ["BECE306L - DCS"],
                ["BECE355L - ACC"], ["BSTS301P - STS"], ["BECE301L - DSP"],
                ["BECE302L - CS"], ["❌ Cancel"]
            ]
            send_message(chat_id, "📚 Choose a subject:", keyboard=make_keyboard(subjects, "Select Subject"))
            return True
            
        if cat == 'labs':
            db.set_session(chat_id, 'addlab:choose_subject')
            labs = [
                ["BECE301P - DSP"], ["BECE405E - FBSD"], ["BECE305P - AME"],
                ["BECE306P - DCS"], ["❌ Cancel"]
            ]
            send_message(chat_id, "🧪 Choose a lab:", keyboard=make_keyboard(labs, "Select Lab"))
            return True

        db.set_session(chat_id, 'add:enter_name', data={'category': cat})
        cat_emoji = {'projects':'📂','studies':'📚','labs':'🧪','general':'✅'}[cat]
        send_message(chat_id,
            f"{cat_emoji} <b>{cat.title()}</b> selected.\n\nWhat's the task name?",
            keyboard=cancel_keyboard()
        )
        return True

    if state in ('add:enter_name', 'addstudy:enter_name', 'addlab:enter_name'):
        if state == 'addstudy:enter_name':
            subject_name = data.get('subject_name', '')
            task_title = f"{subject_name} - {text.strip()}"
            cat = 'studies'
        elif state == 'addlab:enter_name':
            subject_name = data.get('subject_name', '')
            task_title = f"{subject_name} - {text.strip()}"
            cat = 'labs'
        else:
            cat = data.get('category', 'general')
            task_title = text.strip()

        db.set_session(chat_id, 'add:enter_due', data={'category': cat, 'task_title': task_title})
        today = date.today()
        tmr = today + timedelta(days=1)
        send_message(chat_id, f"Task name set: <b>{task_title}</b>\n\nSelect a due date or skip:", keyboard=make_keyboard([
            [today.isoformat(), tmr.isoformat()],
            ["📅 Custom Date", "⏭️ Skip"]
        ], "Select due date..."))
        return True

    if state == 'add:enter_due':
        cat = data.get('category', 'general')
        task_title = data.get('task_title')
        if text.strip() == "📅 Custom Date":
            task_id = db.add_task(chat_id, task_title, category=cat, due_date=None)
            db.set_session(chat_id, 'due:enter_year', data={'task_id': task_id})
            today = date.today()
            y1, y2 = str(today.year), str(today.year + 1)
            send_message(chat_id,
                f"Task created [ID: {task_id}].\n\nSelect Year for Custom Due Date:",
                keyboard=make_keyboard([[y1, y2], ["❌ Cancel"]])
            )
            return True

        due_date = None
        if text.strip() != "⏭️ Skip":
            try:
                dt = datetime.strptime(text.strip(), '%Y-%m-%d')
                due_date = text.strip()
                task_id = db.add_task(chat_id, task_title, category=cat, due_date=due_date)
                data['task_id'] = task_id
                data['year'] = str(dt.year)
                data['month'] = f"{dt.month:02d}"
                data['day'] = f"{dt.day:02d}"
                db.set_session(chat_id, 'due:enter_hour', data=data)
                hours = [
                    ["00", "01", "02", "03", "04", "05"],
                    ["06", "07", "08", "09", "10", "11"],
                    ["12", "13", "14", "15", "16", "17"],
                    ["18", "19", "20", "21", "22", "23"],
                    ["⏭️ Skip Time", "❌ Cancel"]
                ]
                send_message(chat_id, "Date set! Select Hour (24h format):", keyboard=make_keyboard(hours))
                return True
            except:
                pass
        
        task_id = db.add_task(chat_id, task_title, category=cat, due_date=None)
        db.clear_session(chat_id)
        emoji = {'projects':'📂','studies':'📚','labs':'🧪','general':'✅'}.get(cat, '✅')
        send_message(chat_id,
            f"{emoji} Task added to <b>{cat.title()}</b>!\n\n"
            f"<b>{task_title}</b> [ID: {task_id}]\n\n"
            f"Set progress → /progress {task_id}",
            keyboard={'remove_keyboard': True}
        )
        return True

    # ══════════════════════════════════════════
    # ADD NOTE FLOW
    # ══════════════════════════════════════════

    if state == 'addnote:enter_text':
        note_id = db.add_note(chat_id, text.strip())
        db.clear_session(chat_id)
        send_message(chat_id, f"📝 Note saved! [ID: {note_id}]\n\n• {text.strip()}")
        return True

    # ══════════════════════════════════════════
    # ADDSTUDY CUSTOM FLOW
    # ══════════════════════════════════════════
    if state == 'addstudy:choose_subject':
        # "BECE406E - FBSD" -> we keep the whole string "BECE406E - FBSD"
        subject_name = text.strip()
        db.set_session(chat_id, 'addstudy:enter_name', data={'subject_name': subject_name})
        send_message(chat_id, f"📚 What's the task for <b>{subject_name}</b>?", keyboard=cancel_keyboard())
        return True

    # ══════════════════════════════════════════
    # ADDLAB CUSTOM FLOW
    # ══════════════════════════════════════════
    if state == 'addlab:choose_subject':
        # "BECE301P - DSP" -> we keep the whole string "BECE301P - DSP"
        subject_name = text.strip()
        db.set_session(chat_id, 'addlab:enter_name', data={'subject_name': subject_name})
        send_message(chat_id, f"🧪 What's the lab task for <b>{subject_name}</b>?", keyboard=cancel_keyboard())
        return True

    # ══════════════════════════════════════════
    # NEW CONTAINER FLOW
    # Step 1: ask category
    # Step 2: ask name
    # ══════════════════════════════════════════

    if state == 'newcontainer:choose_category':
        cat = parse_category(text)
        if not cat or cat == 'general':
            send_message(chat_id,
                "Please choose Projects, Studies, or Labs 👇",
                keyboard=make_keyboard(
                    [["📂 Projects", "📚 Studies"], ["🧪 Labs"]],
                    "Pick a category..."
                )
            )
            return True
        db.set_session(chat_id, 'newcontainer:enter_name', data={'category': cat})
        send_message(chat_id,
            f"📦 Creating a new <b>{cat.title()}</b> container.\n\nWhat's the container name?",
            keyboard=cancel_keyboard()
        )
        return True

    if state == 'newcontainer:enter_name':
        cat     = data.get('category', 'projects')
        proj_id = db.add_project(chat_id, text.strip(), cat)
        db.clear_session(chat_id)
        send_message(chat_id,
            f"📦 Container created: <b>{text.strip()}</b> [ID: {proj_id}]\n\n"
            f"Add task       → /addctask\n"
            f"View detail    → /container {proj_id}"
        )
        return True

    if state == 'delcontainer:enter_id':
        parsed_id = text.split('-')[0].strip()
        if not parsed_id.isdigit():
            send_message(chat_id, "Please tap a container button or enter a numeric ID:", keyboard=cancel_keyboard())
            return True
        proj_id = int(parsed_id)
        db.delete_project(chat_id, proj_id)
        db.clear_session(chat_id)
        send_message(chat_id, f"🗑️ Container {proj_id} and all its tasks have been deleted.", keyboard={'remove_keyboard': True})
        return True

    # ══════════════════════════════════════════
    # ADD MILESTONE FLOW
    # Step 1: ask project ID
    # Step 2: ask milestone name
    # ══════════════════════════════════════════

    if state == 'addmile:enter_proj':
        if not text.strip().isdigit():
            send_message(chat_id, "Please enter a valid numeric project ID:", keyboard=cancel_keyboard())
            return True
        proj_id = int(text.strip())
        proj = db.get_project(chat_id, proj_id)
        if not proj:
            send_message(chat_id, f"❌ Project {proj_id} not found. Try again:", keyboard=cancel_keyboard())
            return True
        db.set_session(chat_id, 'addmile:enter_name', data={'proj_id': proj_id, 'proj_name': proj.get('title','')})
        send_message(chat_id,
            f"📦 Adding milestone to <b>{proj.get('title','')}</b>.\n\nWhat's the milestone name?",
            keyboard=cancel_keyboard()
        )
        return True

    if state == 'addmile:enter_name':
        proj_id   = data.get('proj_id')
        proj_name = data.get('proj_name', '')
        mile_id   = db.add_milestone(chat_id, proj_id, text.strip())
        db.clear_session(chat_id)
        send_message(chat_id,
            f"📦 Milestone added: <b>{text.strip()}</b> [Mile ID: {mile_id}]\n"
            f"→ Project: {proj_name} [{proj_id}]"
        )
        return True

    # ══════════════════════════════════════════
    # ADD TASK TO CONTAINER FLOW
    # Step 1: ask container ID
    # Step 2: ask task name
    # Step 3: ask due date
    # ══════════════════════════════════════════

    if state == 'addctask:enter_proj':
        parsed_id = text.split('-')[0].strip()
        if not parsed_id.isdigit():
            send_message(chat_id, "Please tap a container button or enter a numeric ID:", keyboard=cancel_keyboard())
            return True
        proj_id = int(parsed_id)
        proj = db.get_project(chat_id, proj_id)
        if not proj:
            send_message(chat_id, f"❌ Container {proj_id} not found. Try again:", keyboard=cancel_keyboard())
            return True
        db.set_session(chat_id, 'addctask:enter_name', data={'proj_id': proj_id, 'cat': proj.get('category', 'projects')})
        send_message(chat_id, f"📦 Adding to <b>{proj.get('title','')}</b>.\n\nWhat's the task name?", keyboard=cancel_keyboard())
        return True

    if state == 'addctask:enter_name':
        data['task_name'] = text.strip()
        db.set_session(chat_id, 'addctask:enter_due', data=data)
        today = date.today()
        tmr = today + timedelta(days=1)
        send_message(chat_id, f"Task name set.\n\nSelect a due date or skip:", keyboard=make_keyboard([
            [today.isoformat(), tmr.isoformat()],
            ["📅 Custom Date", "⏭️ Skip"]
        ], "Select due date..."))
        return True

    if state == 'addctask:enter_due':
        proj_id = data.get('proj_id')
        cat = data.get('cat', 'projects')
        task_name = data.get('task_name')
        if text.strip() == "📅 Custom Date":
            task_id = db.add_task(chat_id, task_name, category=cat, project_id=proj_id, due_date=None)
            db.set_session(chat_id, 'due:enter_year', data={'task_id': task_id})
            today = date.today()
            y1, y2 = str(today.year), str(today.year + 1)
            send_message(chat_id,
                f"Task created [ID: {task_id}].\n\nSelect Year for Custom Due Date:",
                keyboard=make_keyboard([[y1, y2], ["❌ Cancel"]])
            )
            return True

        due_date = None
        if text.strip() != "⏭️ Skip":
            try:
                dt = datetime.strptime(text.strip(), '%Y-%m-%d')
                due_date = text.strip()
                task_id = db.add_task(chat_id, task_name, category=cat, project_id=proj_id, due_date=due_date)
                data['task_id'] = task_id
                data['year'] = str(dt.year)
                data['month'] = f"{dt.month:02d}"
                data['day'] = f"{dt.day:02d}"
                db.set_session(chat_id, 'due:enter_hour', data=data)
                hours = [
                    ["00", "01", "02", "03", "04", "05"],
                    ["06", "07", "08", "09", "10", "11"],
                    ["12", "13", "14", "15", "16", "17"],
                    ["18", "19", "20", "21", "22", "23"],
                    ["⏭️ Skip Time", "❌ Cancel"]
                ]
                send_message(chat_id, "Date set! Select Hour (24h format):", keyboard=make_keyboard(hours))
                return True
            except:
                pass
        
        task_id = db.add_task(chat_id, task_name, category=cat, project_id=proj_id, due_date=None)
        db.clear_session(chat_id)
        send_message(chat_id, f"✅ Task added to container!\n\n<b>{task_name}</b> [ID: {task_id}]", keyboard={'remove_keyboard': True})
        return True

    # ══════════════════════════════════════════
    # DELETE TASK FROM CONTAINER FLOW
    # ══════════════════════════════════════════
    if state == 'delctask:enter_proj':
        parsed_id = text.split('-')[0].strip()
        if not parsed_id.isdigit():
            send_message(chat_id, "Please tap a container button or enter a numeric ID:", keyboard=cancel_keyboard())
            return True
        proj_id = int(parsed_id)
        tasks = db.get_project_tasks(chat_id, proj_id)
        if not tasks:
            send_message(chat_id, "No tasks found in this container.", keyboard={'remove_keyboard': True})
            db.clear_session(chat_id)
            return True
        db.set_session(chat_id, 'delctask:enter_id', data={'proj_id': proj_id})
        buttons = []
        for t in tasks[:20]:
            title = t.get('title', '')
            if len(title) > 25: title = title[:22] + "..."
            buttons.append([f"{t.get('task_id')} - {title}"])
        buttons.append(["❌ Cancel"])
        send_message(chat_id, "Which task do you want to delete?", keyboard=make_keyboard(buttons, "Select a task..."))
        return True

    if state == 'delctask:enter_id':
        parsed_id = text.split('-')[0].strip()
        if not parsed_id.isdigit():
            send_message(chat_id, "Please tap a task button or enter a numeric ID:", keyboard=cancel_keyboard())
            return True
        task_id = int(parsed_id)
        db.delete_task(chat_id, task_id)
        db.clear_session(chat_id)
        send_message(chat_id, f"🗑️ Task {task_id} deleted successfully.", keyboard={'remove_keyboard': True})
        return True

    # ══════════════════════════════════════════
    # DUE DATE FLOW
    # Step 1: ask task ID
    # Step 2: ask year
    # Step 3: ask month
    # Step 4: ask day
    # ══════════════════════════════════════════

    if state == 'due:enter_id':
        parsed_id = text.split('-')[0].strip()
        if not parsed_id.isdigit():
            send_message(chat_id, "Please tap a task button or enter a numeric ID:", keyboard=cancel_keyboard())
            return True
        task_id = int(parsed_id)
        db.set_session(chat_id, 'due:enter_year', data={'task_id': task_id})
        today = date.today()
        y1, y2 = str(today.year), str(today.year + 1)
        send_message(chat_id,
            f"📅 Task {task_id} selected.\n\nSelect Year:",
            keyboard=make_keyboard([[y1, y2], ["❌ Cancel"]])
        )
        return True

    if state == 'due:enter_year':
        year = text.strip()
        data['year'] = year
        db.set_session(chat_id, 'due:enter_month', data=data)
        months = [
            ["01 Jan", "02 Feb", "03 Mar", "04 Apr"],
            ["05 May", "06 Jun", "07 Jul", "08 Aug"],
            ["09 Sep", "10 Oct", "11 Nov", "12 Dec"],
            ["❌ Cancel"]
        ]
        send_message(chat_id, "Select Month:", keyboard=make_keyboard(months))
        return True

    if state == 'due:enter_month':
        month = text.split(' ')[0]
        data['month'] = month
        db.set_session(chat_id, 'due:enter_day', data=data)
        days = []
        row = []
        for d in range(1, 32):
            row.append(f"{d:02d}")
            if len(row) == 7:
                days.append(row)
                row = []
        if row: days.append(row)
        days.append(["❌ Cancel"])
        send_message(chat_id, "Select Day:", keyboard=make_keyboard(days))
        return True

    if state == 'due:enter_day':
        day = text.strip()
        if not day.isdigit():
            send_message(chat_id, "Please select a valid day:", keyboard=cancel_keyboard())
            return True
        data['day'] = day
        db.set_session(chat_id, 'due:enter_hour', data=data)
        hours = [
            ["00", "01", "02", "03", "04", "05"],
            ["06", "07", "08", "09", "10", "11"],
            ["12", "13", "14", "15", "16", "17"],
            ["18", "19", "20", "21", "22", "23"],
            ["⏭️ Skip Time", "❌ Cancel"]
        ]
        send_message(chat_id, "Select Hour (24h format):", keyboard=make_keyboard(hours))
        return True

    if state == 'due:enter_hour':
        hour = text.strip()
        if hour == "⏭️ Skip Time":
            year = data.get('year')
            month = data.get('month')
            day = data.get('day')
            due_date = f"{year}-{month}-{day}"
            task_id = data.get('task_id')
            db.clear_session(chat_id)
            if db.set_due_date(chat_id, task_id, due_date):
                send_message(chat_id, f"📅 Due date set: <b>{fmt_date(due_date)}</b> for task {task_id}", keyboard={'remove_keyboard': True})
            else:
                send_message(chat_id, f"❌ Task {task_id} not found.", keyboard={'remove_keyboard': True})
            return True

        if not hour.isdigit() or not (0 <= int(hour) <= 23):
            send_message(chat_id, "Please select a valid hour:", keyboard=cancel_keyboard())
            return True
            
        data['hour'] = hour
        db.set_session(chat_id, 'due:enter_minute', data=data)
        mins = [
            ["00", "15", "30", "45"],
            ["✏️ Custom", "❌ Cancel"]
        ]
        send_message(chat_id, "Select Minute:", keyboard=make_keyboard(mins))
        return True

    if state == 'due:enter_minute':
        minute = text.strip()
        if minute == "✏️ Custom":
            db.set_session(chat_id, 'due:enter_minute_custom', data=data)
            send_message(chat_id, "Type your minute (0-59):", keyboard=cancel_keyboard())
            return True
        if not minute.isdigit() or not (0 <= int(minute) <= 59):
            send_message(chat_id, "Please select a valid minute:", keyboard=cancel_keyboard())
            return True
            
        year = data.get('year')
        month = data.get('month')
        day = data.get('day')
        hour = data.get('hour')
        due_date = f"{year}-{month}-{day}T{hour}:{int(minute):02d}"
        
        task_id = data.get('task_id')
        db.clear_session(chat_id)
        if db.set_due_date(chat_id, task_id, due_date):
            send_message(chat_id, f"📅 Due date & time set: <b>{due_date.replace('T', ' ')}</b> for task {task_id}", keyboard={'remove_keyboard': True})
        else:
            send_message(chat_id, f"❌ Task {task_id} not found.", keyboard={'remove_keyboard': True})
        return True

    if state == 'due:enter_minute_custom':
        minute = text.strip()
        if not minute.isdigit() or not (0 <= int(minute) <= 59):
            send_message(chat_id, "Please type a valid minute (0-59):", keyboard=cancel_keyboard())
            return True
            
        year = data.get('year')
        month = data.get('month')
        day = data.get('day')
        hour = data.get('hour')
        due_date = f"{year}-{month}-{day}T{hour}:{int(minute):02d}"
        
        task_id = data.get('task_id')
        db.clear_session(chat_id)
        if db.set_due_date(chat_id, task_id, due_date):
            send_message(chat_id, f"📅 Due date & time set: <b>{due_date.replace('T', ' ')}</b> for task {task_id}", keyboard={'remove_keyboard': True})
        else:
            send_message(chat_id, f"❌ Task {task_id} not found.", keyboard={'remove_keyboard': True})
        return True

    # ══════════════════════════════════════════
    # DONE FLOW
    # Step 1: ask task ID
    # ══════════════════════════════════════════

    if state == 'done:enter_id':
        parsed_id = text.split('-')[0].strip()
        if not parsed_id.isdigit():
            send_message(chat_id, "Please tap a task button or enter a numeric ID:", keyboard=cancel_keyboard())
            return True
        task_id = int(parsed_id)
        db.clear_session(chat_id)
        if db.complete_task(chat_id, task_id):
            send_message(chat_id,
                f"🟢 Task {task_id} completed!\n"
                f"Great work! Keep the streak going! 🔥"
            )
        else:
            send_message(chat_id, f"❌ Task {task_id} not found.")
        return True

    # ══════════════════════════════════════════
    # PROGRESS FLOW
    # Step 1: ask task ID
    # Step 2: ask percentage
    # ══════════════════════════════════════════

    if state == 'progress:enter_id':
        parsed_id = text.split('-')[0].strip()
        if not parsed_id.isdigit():
            send_message(chat_id, "Please tap a task button or enter a numeric ID:", keyboard=cancel_keyboard())
            return True
        task_id = int(parsed_id)
        db.set_session(chat_id, 'progress:enter_pct', data={'task_id': task_id})
        send_message(chat_id,
            f"📊 Task {task_id} selected.\n\nEnter progress percentage (0–100):",
            keyboard=make_keyboard(
                [["0", "25", "50"], ["60", "75", "80"], ["90", "95", "100"]],
                "Enter % or tap a button..."
            )
        )
        return True

    if state == 'progress:enter_pct':
        if not text.strip().isdigit():
            send_message(chat_id, "Please enter a number between 0 and 100:", keyboard=cancel_keyboard())
            return True
        task_id = data.get('task_id')
        pct     = max(0, min(100, int(text.strip())))
        db.clear_session(chat_id)
        if db.set_task_progress(chat_id, task_id, pct):
            send_message(chat_id, f"📊 Task {task_id} updated!\n{bar(pct)} {pct}%")
        else:
            send_message(chat_id, f"❌ Task {task_id} not found.")
        return True

    # ══════════════════════════════════════════
    # SEARCH FLOW
    # ══════════════════════════════════════════

    if state == 'search:enter_query':
        db.clear_session(chat_id)
        cmd_search(chat_id, text.strip())
        return True

    # ══════════════════════════════════════════
    # DELNOTE FLOW
    # ══════════════════════════════════════════
    if state == 'delnote:enter_id':
        parsed_id = text.split('-')[0].strip()
        if not parsed_id.isdigit():
            send_message(chat_id, "Please tap a note button or enter a numeric ID:", keyboard=cancel_keyboard())
            return True
        note_id = int(parsed_id)
        db.clear_session(chat_id)
        if db.delete_note(chat_id, note_id):
            send_message(chat_id, f"🗑️ Note {note_id} deleted.")
        else:
            send_message(chat_id, f"❌ Note {note_id} not found.")
        return True

    return False  # no session matched — fall through to command routing

# ─────────────────────────────────────────────
# /start  /help
# ─────────────────────────────────────────────

def cmd_start(chat_id):
    msg = (
        f"🚀 <b>Telegram Productivity OS</b>\n\n{SEP}\n\n"
        f"<b>📊 Dashboards</b>\n"
        f"/home  /today  /week  /month  /stats\n\n"
        f"<b>📂 Categories</b>\n"
        f"/projects  /studies  /labs  /notes\n"
        f"/list      — general tasks\n"
        f"/all       — all tasks across all categories\n\n"
        f"<b>➕ Add (interactive)</b>\n"
        f"/add       — task (asks category + name)\n"
        f"/addnote   — quick note\n"
        f"/newproject — project container\n"
        f"/addmile   — milestone to a project\n"
        f"/addtask   — task inside a project\n\n"
        f"<b>✏️ Manage (interactive)</b>\n"
        f"/done      — mark complete\n"
        f"/progress  — set % progress\n"
        f"/due       — set due date\n"
        f"/project   — view project detail\n"
        f"/search    — search everything\n"
        f"/delnote   — delete a note\n\n"
        f"Type ❌ Cancel at any time to stop.\n\n{SEP}"
    )
    send_message(chat_id, msg)

# ─────────────────────────────────────────────
# DASHBOARD COMMANDS
# ─────────────────────────────────────────────

def cmd_home(chat_id):
    today_str   = date.today().strftime('%A, %d %b %Y')
    overall_pct, completed, total = db.calc_overall_progress(chat_id)
    proj_pct,  _, _ = db.calc_category_progress(chat_id, 'projects')
    study_pct, _, _ = db.calc_category_progress(chat_id, 'studies')
    lab_pct,   _, _ = db.calc_category_progress(chat_id, 'labs')
    notes       = db.get_all_notes(chat_id)
    due_today   = len(db.get_tasks_due_today(chat_id))
    overdue     = len(db.get_overdue_tasks(chat_id))
    due_tmr     = len(db.get_tasks_due_tomorrow(chat_id))

    msg = (
        f"{SEP}\n📅 {today_str}\n\n"
        f"👋 <b>Welcome back, Sanjeev!</b>\n\n"
        f"<b>Overall Progress</b>\n"
        f"{bar(overall_pct)} {overall_pct}%\n"
        f"Completed {completed} / {total} Tasks\n\n"
        f"{SEP}\n\n"
        f"📂 <b>Projects</b>\n{bar(proj_pct)} {proj_pct}%\n\n"
        f"📚 <b>Studies</b>\n{bar(study_pct)} {study_pct}%\n\n"
        f"🧪 <b>Labs</b>\n{bar(lab_pct)} {lab_pct}%\n\n"
        f"📝 <b>Notes</b>  {len(notes)} saved\n\n"
        f"{SEP}\n\n"
        f"🔥 Due Today   : <b>{due_today}</b>\n"
        f"⚠️ Overdue     : <b>{overdue}</b>\n"
        f"📅 Due Tomorrow: <b>{due_tmr}</b>\n\n"
        f"{SEP}\n\nType /projects  /studies  /labs  /notes"
    )
    send_message(chat_id, msg)

def cmd_category(chat_id, category, title, emoji):
    all_tasks = db.get_tasks_by_category(chat_id, category)
    pct, done, total = db.calc_category_progress(chat_id, category)
    cat_cmd = {'projects':'addproject','studies':'addstudy','labs':'addlab'}.get(category,'add')

    msg = f"{SEP}\n\n{emoji} <b>{title.upper()}</b>\n\n"
    msg += f"<b>Progress</b>\n{bar(pct)} {pct}%\n{done} / {total} Completed\n\n{SEP}\n\n"

    if not all_tasks and not db.get_projects_by_category(chat_id, category):
        msg += f"No items yet.\nAdd one: /{cat_cmd} &lt;name&gt; or just /add\n\n"
    else:
        pending        = [t for t in all_tasks if t.get('status') != 'completed']
        completed_list = [t for t in all_tasks if t.get('status') == 'completed']
        
        conts = db.get_projects_by_category(chat_id, category)
        for c in conts:
            msg += f"  📦 <b>{c.get('title')}</b> [ID: {c.get('proj_id')}]\n"
            c_tasks = [t for t in pending if t.get('project_id') == c.get('proj_id')]
            for t in c_tasks:
                icon  = status_icon(t.get('status'), t.get('due_date'))
                tpct  = int(t.get('progress', 0))
                due   = f'\n    Due {fmt_date(t.get("due_date"))}' if t.get('due_date') else ''
                msg  += f"    {icon} <b>{t.get('title','')}</b> [{t.get('task_id')}]\n    {bar(tpct, 4)} {tpct}%{due}\n\n"
            if not c_tasks:
                msg += "    (Empty container)\n\n"

        standalone = [t for t in pending if not t.get('project_id')]
        for t in standalone:
            icon  = status_icon(t.get('status'), t.get('due_date'))
            tpct  = int(t.get('progress', 0))
            due   = f'\nDue {fmt_date(t.get("due_date"))}' if t.get('due_date') else ''
            msg  += f"{icon} <b>{t.get('title','')}</b> [{t.get('task_id')}]\n{bar(tpct)} {tpct}%{due}\n\n"
            
        for t in completed_list[-3:]:
            msg += f"🟢 <b>{t.get('title','')}</b>\n{bar(100)}\n\n"
    msg += SEP
    send_message(chat_id, msg)

def cmd_container_detail(chat_id, proj_id_str):
    if not proj_id_str.strip().isdigit():
        # Start interactive flow
        db.set_session(chat_id, 'view_project:enter_id')
        send_message(chat_id, "Enter the Container ID to view:", keyboard=cancel_keyboard())
        return
    proj_id = int(proj_id_str.strip())
    proj    = db.get_project(chat_id, proj_id)
    if not proj:
        send_message(chat_id, f"❌ Container {proj_id} not found.")
        return
    tasks      = db.get_project_tasks(chat_id, proj_id)
    milestones = db.get_project_milestones(chat_id, proj_id)
    pct        = db.calc_project_progress(chat_id, proj_id)

    msg = f"{SEP}\n\n📦 <b>{proj.get('title','')}</b> (Container)\n\n"
    msg += f"<b>Overall Progress</b>\n{bar(pct)} {pct}%\n\n{SEP}\n\n"

    if milestones:
        for m in milestones:
            mstatus    = m.get('status', 'pending')
            micon      = '✔' if mstatus == 'completed' else '⬜'
            mile_tasks = [t for t in tasks if str(t.get('milestone_id','')) == str(m.get('mile_id',''))]
            m_done     = len([t for t in mile_tasks if t.get('status') == 'completed'])
            m_pct      = round(m_done / len(mile_tasks) * 100) if mile_tasks else (100 if mstatus=='completed' else 0)
            msg += f"<b>{micon} {m.get('title','')}</b>\n{bar(m_pct)} {m_pct}%\n"
            for t in mile_tasks:
                ticon = '✔' if t.get('status')=='completed' else '⬜'
                msg  += f"  {ticon} {t.get('title','')} [{t.get('task_id')}]\n"
            msg += "\n"
    else:
        for t in tasks:
            ticon = '✔' if t.get('status')=='completed' else '⬜'
            tpct  = int(t.get('progress', 0))
            msg  += f"{ticon} {t.get('title','')} [{t.get('task_id')}]\n{bar(tpct)} {tpct}%\n\n"
    msg += SEP
    send_message(chat_id, msg)

def cmd_notes(chat_id):
    notes = db.get_all_notes(chat_id)
    msg   = f"📝 <b>QUICK NOTES</b>  {len(notes)} Notes\n\n{SEP}\n\n"
    if not notes:
        msg += "No notes yet.\nSend /addnote to add one."
    else:
        for n in notes[:25]:
            msg += f"• {n.get('text','')} [{n.get('note_id')}]\n"
    msg += f"\n\n{SEP}\nDelete a note: /delnote"
    send_message(chat_id, msg)

def cmd_today(chat_id):
    today       = date.today().isoformat()
    all_tasks   = db.get_all_tasks(chat_id)
    today_tasks = [t for t in all_tasks if t.get('due_date') == today]
    overdue_t   = db.get_overdue_tasks(chat_id)
    done        = len([t for t in today_tasks if t.get('status') == 'completed'])
    total       = len(today_tasks)
    pct         = round(done / total * 100) if total > 0 else 0

    msg = f"<b>Today</b>\n{bar(pct)} {pct}%\n{done} / {total} Completed\n\n{SEP}\n\n"
    if overdue_t:
        msg += "⚫ <b>Overdue</b>\n"
        for t in overdue_t[:5]:
            msg += f"⚫ {t.get('title','')} [{t.get('task_id')}] — {fmt_date(t.get('due_date'))}\n"
        msg += "\n"
    pending_today = [t for t in today_tasks if t.get('status') != 'completed']
    done_today    = [t for t in today_tasks if t.get('status') == 'completed']
    for t in pending_today:
        icon = status_icon(t.get('status'), t.get('due_date'))
        msg += f"{icon} {t.get('title','')} [{t.get('task_id')}]\n"
    if pending_today: msg += "\n"
    for t in done_today:
        msg += f"🟢 {t.get('title','')}\n"
    if not today_tasks and not overdue_t:
        msg += "🎉 No tasks due today!"
    msg += f"\n\n{SEP}"
    send_message(chat_id, msg)

def cmd_week(chat_id):
    days      = db.get_weekly_stats(chat_id)
    today     = date.today().isoformat()
    max_count = max((d['completed'] for d in days), default=1) or 1
    total_done = sum(d['completed'] for d in days)
    week_pct  = min(100, round(total_done / (max_count * 7) * 100))

    msg = f"<b>Week Progress</b>\n{bar(week_pct)} {week_pct}%\n\n{SEP}\n\n"
    for d in days:
        pct      = min(100, round(d['completed'] / max_count * 100))
        day_name = datetime.strptime(d['date'], '%Y-%m-%d').strftime('%A')
        marker   = ' ← Today' if d['date'] == today else ''
        msg     += f"<b>{day_name}</b>{marker}\n{bar(pct)} {d['completed']} done\n\n"
    msg += SEP
    send_message(chat_id, msg)

def cmd_month(chat_id):
    month_name = date.today().strftime('%B %Y')
    overall_pct, comp, total = db.calc_overall_progress(chat_id)
    proj_pct,  _, _ = db.calc_category_progress(chat_id, 'projects')
    study_pct, _, _ = db.calc_category_progress(chat_id, 'studies')
    lab_pct,   _, _ = db.calc_category_progress(chat_id, 'labs')

    msg = (
        f"<b>{month_name}</b>\n\n"
        f"<b>Overall</b>\n{bar(overall_pct)} {overall_pct}%\n\n{SEP}\n\n"
        f"📂 <b>Projects</b>\n{bar(proj_pct)} {proj_pct}%\n\n"
        f"📚 <b>Studies</b>\n{bar(study_pct)} {study_pct}%\n\n"
        f"🧪 <b>Labs</b>\n{bar(lab_pct)} {lab_pct}%\n\n{SEP}"
    )
    send_message(chat_id, msg)

def cmd_stats(chat_id):
    s = db.get_stats(chat_id)
    msg = (
        f"{SEP}\n\n<b>📊 Lifetime Statistics</b>\n\n"
        f"✅ Completed\n<b>{s['total_completed']}</b>\n\n"
        f"⏳ Pending\n<b>{s['pending']}</b>\n\n"
        f"⚠️ Overdue\n<b>{s['overdue']}</b>\n\n"
        f"📈 Completion Rate\n<b>{s['completion_rate']}%</b>\n\n"
        f"🔥 Current Streak\n<b>{s['current_streak']} Days</b>\n\n"
        f"🏆 Longest Streak\n<b>{s['longest_streak']} Days</b>\n\n{SEP}"
    )
    send_message(chat_id, msg)

def cmd_search(chat_id, query):
    if not query:
        send_message(chat_id, "Usage: /search &lt;query&gt;")
        return
    results = db.search_all(chat_id, query)
    msg     = f"🔍 <b>Search: {query}</b>\n\n{SEP}\n\n"
    found   = False
    if results['projects']:
        msg += "📂 <b>Projects</b>\n"
        for p in results['projects']:
            pct = db.calc_project_progress(chat_id, p.get('proj_id'))
            due = f" — Due {fmt_date(p.get('due_date'))}" if p.get('due_date') else ''
            msg += f"  • {p.get('title','')} [{p.get('proj_id')}]{due}\n    {bar(pct,6)} {pct}%\n\n"
        found = True
    if results['tasks']:
        msg += "✅ <b>Tasks</b>\n"
        for t in results['tasks']:
            icon = status_icon(t.get('status'), t.get('due_date'))
            tpct = int(t.get('progress', 0))
            due  = f" — Due {fmt_date(t.get('due_date'))}" if t.get('due_date') else ''
            msg += f"  {icon} {t.get('title','')} [{t.get('task_id')}]{due}\n    {bar(tpct,6)} {tpct}%\n\n"
        found = True
    if results['notes']:
        msg += "📝 <b>Notes</b>\n"
        for n in results['notes'][:5]:
            msg += f"  • {n.get('text','')[:60]} [{n.get('note_id')}]\n"
        found = True
    if not found:
        msg += f"No results found for '<b>{query}</b>'"
    msg += f"\n\n{SEP}"
    send_message(chat_id, msg)

def cmd_all(chat_id):
    all_tasks = db.get_all_tasks(chat_id)
    all_containers = db.get_all_projects(chat_id)
    
    pending = [t for t in all_tasks if t.get('status') != 'completed']
    
    if not pending and not all_containers:
        send_message(chat_id, f"📋 <b>ALL TASKS</b>\n\n{SEP}\n\n🎉 No pending tasks anywhere!")
        return

    msg = f"📋 <b>ALL TASKS</b>\n\n{SEP}\n\n"
    
    cats = ['projects', 'studies', 'labs', 'general']
    for cat in cats:
        cat_tasks = [t for t in pending if t.get('category') == cat]
        cat_conts = [c for c in all_containers if c.get('category') == cat]
        
        if not cat_tasks and not cat_conts:
            continue
            
        emoji = {'projects':'📂','studies':'📚','labs':'🧪','general':'✅'}.get(cat, '✅')
        msg += f"{emoji} <b>{cat.upper()}</b>\n"
        
        for c in cat_conts:
            c_tasks = [t for t in cat_tasks if t.get('project_id') == c.get('proj_id')]
            msg += f"  📦 <b>{c.get('title')}</b> [ID: {c.get('proj_id')}]\n"
            for t in c_tasks:
                icon = status_icon(t.get('status'), t.get('due_date'))
                due  = f" [Due {fmt_date(t.get('due_date'))}]" if t.get('due_date') else ""
                msg += f"    {icon} {t.get('title','')} <b>[{t.get('task_id')}]</b>{due}\n"
            if not c_tasks:
                msg += f"    (Empty container)\n"
        
        standalone = [t for t in cat_tasks if not t.get('project_id')]
        for t in standalone:
            icon = status_icon(t.get('status'), t.get('due_date'))
            due  = f" [Due {fmt_date(t.get('due_date'))}]" if t.get('due_date') else ""
            msg += f"  {icon} {t.get('title','')} <b>[{t.get('task_id')}]</b>{due}\n"
            
        msg += "\n"
        
    msg += SEP
    send_message(chat_id, msg)

# ─────────────────────────────────────────────
# COMMAND ROUTER
# ─────────────────────────────────────────────

def handle_command(chat_id, text, event=None):
    text  = text.strip()
    parts = text.split(maxsplit=1)
    cmd   = parts[0].lower().split('@')[0]
    rest  = parts[1].strip() if len(parts) > 1 else ''
    args  = rest.split() if rest else []

    if cmd in ('/start', '/help'):
        db.clear_session(chat_id)
        cmd_start(chat_id)

    elif cmd == '/home':
        cmd_home(chat_id)
    elif cmd == '/projects':
        cmd_category(chat_id, 'projects', 'Projects', '📂')
    elif cmd == '/studies':
        cmd_category(chat_id, 'studies',  'Studies',  '📚')
    elif cmd == '/labs':
        cmd_category(chat_id, 'labs',     'Labs',     '🧪')
    elif cmd == '/notes':
        cmd_notes(chat_id)
    elif cmd == '/today':
        cmd_today(chat_id)
    elif cmd == '/week':
        cmd_week(chat_id)
    elif cmd == '/month':
        cmd_month(chat_id)
    elif cmd == '/stats':
        cmd_stats(chat_id)

    # ── Interactive flows ──────────────────────────────────────

    elif cmd == '/add':
        if rest:
            # Inline shortcut: /add Buy bread
            task_id = db.add_task(chat_id, rest, category='general')
            send_message(chat_id, f"✅ Task added: <b>{rest}</b> [ID: {task_id}]")
        else:
            db.set_session(chat_id, 'add:choose_category')
            send_message(chat_id, "Which category?", keyboard=category_keyboard())

    elif cmd in ('/addproject', '/addstudy', '/addlab'):
        cat_map = {'/addproject': 'projects', '/addstudy': 'studies', '/addlab': 'labs'}
        cat     = cat_map[cmd]
        
        # Custom flow for /addstudy
        if cmd == '/addstudy' and not rest:
            db.set_session(chat_id, 'addstudy:choose_subject')
            subjects = [
                ["BECE406E - FBSD"],
                ["BECE305L - AME"],
                ["BECE306L - DCS"],
                ["BECE355L - ACC"],
                ["BSTS301P - STS"],
                ["BECE301L - DSP"],
                ["BECE302L - CS"],
                ["❌ Cancel"]
            ]
            send_message(chat_id, "📚 Choose a subject:", keyboard=make_keyboard(subjects, "Select Subject"))
            return

        # Custom flow for /addlab
        if cmd == '/addlab' and not rest:
            db.set_session(chat_id, 'addlab:choose_subject')
            labs = [
                ["BECE301P - DSP"],
                ["BECE405E - FBSD"],
                ["BECE305P - AME"],
                ["BECE306P - DCS"],
                ["❌ Cancel"]
            ]
            send_message(chat_id, "🧪 Choose a lab:", keyboard=make_keyboard(labs, "Select Lab"))
            return

        if rest:
            task_id = db.add_task(chat_id, rest, category=cat)
            emoji   = {'projects':'📂','studies':'📚','labs':'🧪'}[cat]
            send_message(chat_id, f"{emoji} Task added to <b>{cat.title()}</b>: <b>{rest}</b> [ID: {task_id}]")
        else:
            db.set_session(chat_id, 'add:enter_name', data={'category': cat})
            emoji = {'projects':'📂','studies':'📚','labs':'🧪'}[cat]
            send_message(chat_id, f"{emoji} What's the task name?", keyboard=cancel_keyboard())

    elif cmd == '/addnote':
        if rest:
            note_id = db.add_note(chat_id, rest)
            send_message(chat_id, f"📝 Note saved! [ID: {note_id}]")
        else:
            db.set_session(chat_id, 'addnote:enter_text')
            send_message(chat_id, "📝 What's your note?", keyboard=cancel_keyboard())

    elif cmd == '/addcontainer':
        if rest:
            parts2 = rest.split(maxsplit=1)
            if len(parts2) == 2 and parts2[0].lower() in ('projects','studies','labs'):
                proj_id = db.add_project(chat_id, parts2[1], parts2[0].lower())
                send_message(chat_id, f"📦 Container created: <b>{parts2[1]}</b> [ID: {proj_id}]")
                return
        db.set_session(chat_id, 'newcontainer:choose_category')
        send_message(chat_id, "Which category for this container?",
            keyboard=make_keyboard([["📂 Projects","📚 Studies"],["🧪 Labs"]],"Pick category...")
        )

    elif cmd == '/delcontainer':
        containers = db.get_all_projects(chat_id)
        if not containers:
            send_message(chat_id, "You don't have any containers.")
            return
        db.set_session(chat_id, 'delcontainer:enter_id')
        buttons = [[f"{c.get('proj_id')} - {c.get('title')}"] for c in containers[:20]]
        buttons.append(["❌ Cancel"])
        send_message(chat_id, "Which container do you want to delete?", keyboard=make_keyboard(buttons, "Select a container..."))

    elif cmd == '/addmile':
        if len(args) >= 2 and args[0].isdigit():
            name    = ' '.join(args[1:])
            proj_id = int(args[0])
            mile_id = db.add_milestone(chat_id, proj_id, name)
            send_message(chat_id, f"📦 Milestone added: <b>{name}</b> [Mile ID: {mile_id}]")
        else:
            db.set_session(chat_id, 'addmile:enter_proj')
            send_message(chat_id, "Enter the Container ID to add a milestone to:", keyboard=cancel_keyboard())

    elif cmd == '/addctask':
        containers = db.get_all_projects(chat_id)
        if not containers:
            send_message(chat_id, "You don't have any containers.")
            return
        db.set_session(chat_id, 'addctask:enter_proj')
        buttons = [[f"{c.get('proj_id')} - {c.get('title')}"] for c in containers[:20]]
        buttons.append(["❌ Cancel"])
        send_message(chat_id, "Which container do you want to add a task to?", keyboard=make_keyboard(buttons, "Select a container..."))

    elif cmd == '/delctask':
        containers = db.get_all_projects(chat_id)
        if not containers:
            send_message(chat_id, "You don't have any containers.")
            return
        db.set_session(chat_id, 'delctask:enter_proj')
        buttons = [[f"{c.get('proj_id')} - {c.get('title')}"] for c in containers[:20]]
        buttons.append(["❌ Cancel"])
        send_message(chat_id, "Which container do you want to delete a task from?", keyboard=make_keyboard(buttons, "Select a container..."))

    elif cmd == '/del':
        pending = [t for t in db.get_all_tasks(chat_id) if t.get('status') != 'completed']
        if not pending:
            send_message(chat_id, "🎉 No pending tasks to delete!")
            return
        db.set_session(chat_id, 'del:enter_id')
        send_message(chat_id, "Which task do you want to delete?", keyboard=pending_tasks_keyboard(pending))

    elif cmd == '/done':
        if args and args[0].isdigit():
            task_id = int(args[0])
            if db.complete_task(chat_id, task_id):
                send_message(chat_id, f"🟢 Task {task_id} completed! 🔥")
            else:
                send_message(chat_id, f"❌ Task {task_id} not found.")
        else:
            pending = [t for t in db.get_all_tasks(chat_id) if t.get('status') != 'completed']
            if not pending:
                send_message(chat_id, "🎉 No pending tasks to complete!")
                return
            db.set_session(chat_id, 'done:enter_id')
            send_message(chat_id, "Which task did you complete?", keyboard=pending_tasks_keyboard(pending))

    elif cmd == '/progress':
        if len(args) >= 2 and args[0].isdigit() and args[1].isdigit():
            task_id = int(args[0])
            pct     = max(0, min(100, int(args[1])))
            if db.set_task_progress(chat_id, task_id, pct):
                send_message(chat_id, f"📊 Task {task_id} updated!\n{bar(pct)} {pct}%")
            else:
                send_message(chat_id, f"❌ Task {task_id} not found.")
        else:
            pending = [t for t in db.get_all_tasks(chat_id) if t.get('status') != 'completed']
            if not pending:
                send_message(chat_id, "🎉 No pending tasks to update!")
                return
            db.set_session(chat_id, 'progress:enter_id')
            send_message(chat_id, "Which task do you want to update?", keyboard=pending_tasks_keyboard(pending))

    elif cmd == '/due':
        if len(args) >= 2 and args[0].isdigit():
            task_id  = int(args[0])
            due_date = args[1]
            try:
                datetime.strptime(due_date, '%Y-%m-%d')
                if db.set_due_date(chat_id, task_id, due_date):
                    send_message(chat_id, f"📅 Due date set: <b>{fmt_date(due_date)}</b> for task {task_id}")
                else:
                    send_message(chat_id, f"❌ Task {task_id} not found.")
            except ValueError:
                send_message(chat_id, "❌ Invalid date. Use YYYY-MM-DD format.")
        else:
            pending = [t for t in db.get_all_tasks(chat_id) if t.get('status') != 'completed']
            if not pending:
                send_message(chat_id, "🎉 No pending tasks to update!")
                return
            db.set_session(chat_id, 'due:enter_id')
            send_message(chat_id, "Which task needs a due date?", keyboard=pending_tasks_keyboard(pending))

    elif cmd == '/container':
        cmd_container_detail(chat_id, rest)

    elif cmd == '/search':
        if rest:
            cmd_search(chat_id, rest)
        else:
            db.set_session(chat_id, 'search:enter_query')
            send_message(chat_id, "🔍 What would you like to search for?", keyboard=cancel_keyboard())

    elif cmd == '/app':
        # Send an inline keyboard button to launch the Web App
        # Pass chat_id in URL so we don't rely on tg.initDataUnsafe
        domain = event.get('requestContext', {}).get('domainName', 'kwhhu2dlepvm3rmcgyjruuyq7u0lgzrw.lambda-url.eu-north-1.on.aws') if event else 'kwhhu2dlepvm3rmcgyjruuyq7u0lgzrw.lambda-url.eu-north-1.on.aws'
        web_app_url = f"https://{domain}/?action=webapp&cid={chat_id}"
        keyboard = {
            "inline_keyboard": [[
                {"text": "\U0001f680 Open Dashboard", "web_app": {"url": web_app_url}}
            ]]
        }
        send_message(chat_id, "Tap the button below to open your Mini App Dashboard:", keyboard=keyboard)

    elif cmd == '/delnote':
        if args and args[0].isdigit():
            note_id = int(args[0])
            if db.delete_note(chat_id, note_id):
                send_message(chat_id, f"🗑️ Note {note_id} deleted.")
            else:
                send_message(chat_id, f"❌ Note {note_id} not found.")
        else:
            notes = db.get_all_notes(chat_id)
            if not notes:
                send_message(chat_id, "You have no notes to delete!")
                return
            db.set_session(chat_id, 'delnote:enter_id')
            send_message(chat_id, "Which note do you want to delete?", keyboard=pending_notes_keyboard(notes))

    elif cmd == '/cancel':
        db.clear_session(chat_id)
        send_message(chat_id, "❌ Cancelled.")

    elif cmd == '/list':
        cmd_category(chat_id, 'general', 'All Tasks', '✅')
    elif cmd == '/all':
        cmd_all(chat_id)
    elif cmd == '/reset':
        db.set_session(chat_id, 'reset:confirm')
        buttons = [["⚠️ YES WIPE EVERYTHING"], ["❌ Cancel"]]
        send_message(chat_id, "🚨 <b>WARNING!</b> 🚨\n\nAre you absolutely sure you want to wipe ALL tasks, projects, notes, and stats? This CANNOT be undone.", keyboard=make_keyboard(buttons, "Confirm reset"))

    else:
        send_message(chat_id, "❓ Unknown command. Send /help to see all commands.")

# ─────────────────────────────────────────────
# LAMBDA ENTRY POINT
# ─────────────────────────────────────────────

def lambda_handler(event, context):
    try:

        # ─────────────────────────────────────────────
        # CORS PREFLIGHT (OPTIONS) - required for Mini App fetch
        # ─────────────────────────────────────────────
        http_method = event.get('requestContext', {}).get('http', {}).get('method', '') or event.get('httpMethod', '')
        if http_method == 'OPTIONS':
            return {
                'statusCode': 200,
                'headers': {
                    'Access-Control-Allow-Origin': '*',
                    'Access-Control-Allow-Methods': 'GET, POST, OPTIONS',
                    'Access-Control-Allow-Headers': 'Content-Type, Authorization',
                    'Access-Control-Max-Age': '86400',
                },
                'body': ''
            }

        # ─────────────────────────────────────────────
        # WIDGET & WEB APP API ENDPOINTS (GET)
        # ─────────────────────────────────────────────
        query_params = event.get('queryStringParameters') or {}
        # For HTTP requests, action comes from query params.
        # For EventBridge cron triggers, action is in the event payload directly.
        action = query_params.get('action') or event.get('action')
        
        if action == 'webapp':
            html = get_webapp_html()
            return {
                'statusCode': 200,
                'headers': {'Content-Type': 'text/html', 'Access-Control-Allow-Origin': '*'},
                'body': html
            }
            
        elif action == 'widget':
            chat_id_str = query_params.get('chat_id')
            if not chat_id_str:
                return {'statusCode': 400, 'headers': {'Access-Control-Allow-Origin': '*'}, 'body': 'Missing chat_id'}
            try:
                widget_chat_id = int(chat_id_str)
                all_tasks = db.get_all_tasks(widget_chat_id) or []
                today_str = date.today().strftime('%Y-%m-%d')

                def safe_task(t):
                    return {
                        'id':       int(t.get('task_id') or 0),
                        'title':    str(t.get('title') or ''),
                        'progress': int(t.get('progress') or 0),
                        'status':   str(t.get('status') or 'pending'),
                        'due_date': str(t.get('due_date') or ''),
                        'category': str(t.get('category') or 'general'),
                        'project_id': int(t.get('project_id')) if t.get('project_id') else None
                    }

                all_safe = [safe_task(t) for t in all_tasks]
                pending_tasks = [t for t in all_safe if t['status'] != 'completed']
                completed_count = len([t for t in all_safe if t['status'] == 'completed'])
                total = len(all_safe)
                overall_pct = round(completed_count / total * 100) if total > 0 else 0

                cats = ['projects', 'studies', 'labs', 'general']
                categories = {}
                cat_pct = {}
                for cat in cats:
                    ct = [t for t in all_safe if t['category'] == cat]
                    categories[cat] = ct
                    done_n = len([t for t in ct if t['status'] == 'completed'])
                    cat_pct[cat] = round(done_n / len(ct) * 100) if ct else 0

                notes_raw = db.get_all_notes(widget_chat_id) or []
                notes = [{'id': int(n.get('note_id') or 0), 'content': str(n.get('text') or '')} for n in notes_raw]

                containers_raw = db.get_all_projects(widget_chat_id) or []
                containers = []
                for c in containers_raw:
                    c_id = int(c.get('proj_id'))
                    pct = db.calc_project_progress(widget_chat_id, c_id)
                    containers.append({'id': c_id, 'title': c.get('title'), 'category': c.get('category'), 'progress': pct})

                return {
                    'statusCode': 200,
                    'headers': {'Content-Type': 'application/json', 'Access-Control-Allow-Origin': '*'},
                    'body': json.dumps({
                        'pending_count': len(pending_tasks),
                        'pending_tasks': pending_tasks,
                        'overall_pct':   overall_pct,
                        'completed':     completed_count,
                        'total_pending': total - completed_count,
                        'categories':    categories,
                        'cat_pct':       cat_pct,
                        'notes':         notes,
                        'containers':    containers
                    })
                }
            except Exception as we:
                import traceback
                return {
                    'statusCode': 500,
                    'headers': {'Content-Type': 'application/json', 'Access-Control-Allow-Origin': '*'},
                    'body': json.dumps({'error': str(we), 'trace': traceback.format_exc()})
                }

        elif action in ('add_task', 'add_note', 'complete_task', 'delete_note', 'delete_task', 'delete_container', 'update_task', 'update_order', 'reset_sort') and http_method == 'POST':
            try:
                body = json.loads(event.get('body', '{}'))
                req_chat_id = int(body.get('chat_id'))
                
                if action == 'add_task':
                    title = body.get('title')
                    category = body.get('category', 'general')
                    due_date = body.get('due_date')
                    if not due_date:
                        due_date = None
                    proj_id = body.get('project_id')
                    db.add_task(req_chat_id, title, category=category, due_date=due_date, project_id=proj_id)
                    
                elif action == 'add_note':
                    text = body.get('content')
                    db.add_note(req_chat_id, text)
                    
                elif action == 'complete_task':
                    task_id = int(body.get('task_id'))
                    db.complete_task(req_chat_id, task_id)
                    
                elif action == 'delete_note':
                    note_id = int(body.get('note_id'))
                    db.delete_note(req_chat_id, note_id)
                    
                elif action == 'delete_task':
                    task_id = int(body.get('task_id'))
                    db.delete_task(req_chat_id, task_id)
                    
                elif action == 'delete_container':
                    proj_id = int(body.get('proj_id'))
                    db.delete_project(req_chat_id, proj_id)
                    
                elif action == 'update_task':
                    task_id = int(body.get('task_id'))
                    title = body.get('title')
                    due_date = body.get('due_date')
                    if not due_date: due_date = None
                    proj_id = body.get('project_id')
                    category = body.get('category')
                    db.update_task(req_chat_id, task_id, title=title, due_date=due_date, project_id=proj_id, category=category)
                    
                elif action == 'update_order':
                    task_ids = body.get('task_ids', [])
                    db.update_task_orders(req_chat_id, task_ids)
                    
                elif action == 'reset_sort':
                    db.reset_task_orders(req_chat_id)
                
                return {
                    'statusCode': 200,
                    'headers': {'Content-Type': 'application/json', 'Access-Control-Allow-Origin': '*'},
                    'body': json.dumps({'success': True})
                }
            except Exception as e:
                import traceback
                return {
                    'statusCode': 500,
                    'headers': {'Content-Type': 'application/json', 'Access-Control-Allow-Origin': '*'},
                    'body': json.dumps({'error': str(e), 'trace': traceback.format_exc()})
                }
            
        # ─────────────────────────────────────────────
        # CRON REMINDERS (AWS EventBridge or HTTP GET)
        # ─────────────────────────────────────────────
        event_source = event.get('source', '')
        
        if action == 'minute_cron':
            chat_id = int(os.environ.get('ALLOWED_CHAT_ID', 0))
            if chat_id:
                # Use IST (UTC+5:30) for comparison, same as how tasks are set
                from datetime import timezone, timedelta as td
                IST = timezone(td(hours=5, minutes=30))
                now = datetime.now(IST).replace(tzinfo=None)
                all_tasks = db.get_all_tasks(chat_id)
                for t in all_tasks:
                    if t.get('status') == 'completed': continue
                    due_date_str = t.get('due_date')
                    if not due_date_str or 'T' not in due_date_str: continue
                    try:
                        due_dt = datetime.strptime(due_date_str, '%Y-%m-%dT%H:%M')
                        delta = due_dt - now
                        hours_left = delta.total_seconds() / 3600
                        
                        # Each reminder fires ONLY in its own exclusive window:
                        # 24h  → fires when 23h < hours_left <= 24h
                        # 1.5h → fires when 1h  < hours_left <= 1.5h
                        # 30m  → fires when 0   < hours_left <= 0.5h
                        if 0 < hours_left <= 0.5 and not t.get('reminded_30m'):
                            send_message(chat_id, f"🚨 <b>URGENT — 30 Minutes Left!</b>\n\n📋 {t.get('title')}\n⏰ Due: {due_date_str.replace('T', ' ')}")
                            db.set_reminder_flag(chat_id, t.get('task_id'), 'reminded_30m')
                        elif 1.0 < hours_left <= 1.5 and not t.get('reminded_90m'):
                            send_message(chat_id, f"🔔 <b>Reminder — 1.5 Hours Left</b>\n\n📋 {t.get('title')}\n⏰ Due: {due_date_str.replace('T', ' ')}")
                            db.set_reminder_flag(chat_id, t.get('task_id'), 'reminded_90m')
                        elif 23.0 < hours_left <= 24.0 and not t.get('reminded_24h'):
                            send_message(chat_id, f"🔔 <b>Reminder — 24 Hours Left</b>\n\n📋 {t.get('title')}\n⏰ Due: {due_date_str.replace('T', ' ')}")
                            db.set_reminder_flag(chat_id, t.get('task_id'), 'reminded_24h')
                    except Exception as e:
                        print(f"cron parse error {e}")
            return {'statusCode': 200, 'body': 'Minute cron executed'}

        if action == 'daily_summary' or action == 'cron' or (event_source == 'aws.events' and action != 'minute_cron'):
            chat_id = int(os.environ.get('ALLOWED_CHAT_ID', 0))
            if chat_id:
                import random

                # ── IST-aware greeting (UTC+5:30) ──────────────────
                ist_hour = (datetime.utcnow().hour + 5) % 24
                ist_hour = (ist_hour * 60 + 30 + datetime.utcnow().minute) // 60 % 24
                if ist_hour < 12:
                    greeting = "🌅 Good Morning"
                    energy   = "Start strong — every task you finish today is a win! 💪"
                elif ist_hour < 17:
                    greeting = "☀️ Good Afternoon"
                    energy   = "Keep the momentum going — you're doing great! 🔥"
                elif ist_hour < 20:
                    greeting = "🌆 Good Evening"
                    energy   = "Evening check-in — let's wrap up what's left! 🎯"
                else:
                    greeting = "🌙 Good Night"
                    energy   = "Plan for tomorrow now so you wake up ready! 📋"

                # ── Motivational quotes ─────────────────────────────
                quotes = [
                    "\"The secret of getting ahead is getting started.\" — Mark Twain",
                    "\"It always seems impossible until it's done.\" — Nelson Mandela",
                    "\"Don't watch the clock; do what it does. Keep going.\" — Sam Levenson",
                    "\"You don't have to be great to start, but you have to start to be great.\" — Zig Ziglar",
                    "\"Small progress is still progress. Keep going!\" 🚀",
                    "\"Discipline is choosing between what you want now and what you want most.\"",
                    "\"Success is the sum of small efforts, repeated day in and day out.\" — R. Collier",
                    "\"Push yourself, because no one else is going to do it for you.\" 💯",
                    "\"Dream it. Believe it. Build it.\" 🏆",
                    "\"Focus on being productive instead of busy.\" — Tim Ferriss",
                    # Sanjeev's personal quotes 💙
                    "Never break down. No matter how hard it gets — you are stronger than the moment. 🔥",
                    "Don't forget what you had. Your past struggles built who you are today. 🙏",
                    "To get something, equal value must be lost. — The Law of Equivalent Exchange ⚖️",
                    "With great power comes great responsibility. — Uncle Ben 🕷️",
                ]
                quote = random.choice(quotes)

                # ── Fetch all data ──────────────────────────────────
                today_str  = date.today().strftime('%Y-%m-%d')
                all_tasks  = db.get_all_tasks(chat_id)
                pending    = [t for t in all_tasks if t.get('status') != 'completed']
                completed  = [t for t in all_tasks if t.get('status') == 'completed']
                today_due  = [t for t in pending if t.get('due_date') == today_str]
                overdue    = [t for t in pending if t.get('due_date') and t.get('due_date') < today_str]
                notes      = db.get_all_notes(chat_id) or []

                # ── Progress bar helper ─────────────────────────────
                def pbar(done, total, length=10):
                    pct   = round(done / total * 100) if total else 0
                    filled = round(pct / 100 * length)
                    return f"{'█' * filled}{'░' * (length - filled)} {pct}%"

                overall_pct = pbar(len(completed), len(all_tasks))

                # ── Per-category progress ───────────────────────────
                cat_lines = ""
                for cat_key, cat_emoji in [('projects','📂'),('studies','📚'),('labs','🧪'),('general','✅')]:
                    ct     = [t for t in all_tasks if t.get('category') == cat_key]
                    ct_done= [t for t in ct if t.get('status') == 'completed']
                    if ct:
                        cat_lines += f"{cat_emoji} {cat_key.title()}: {pbar(len(ct_done), len(ct), 8)}\n"

                # ── Build message ───────────────────────────────────
                sep = "━━━━━━━━━━━━━━━━━━━━━━━━━━"
                msg = (
                    f"{greeting}, <b>Sanjeev!</b>\n"
                    f"{sep}\n\n"
                    f"💬 <i>{quote}</i>\n\n"
                    f"{energy}\n\n"
                    f"{sep}\n\n"
                    f"<b>📊 Overall Progress</b>\n"
                    f"{overall_pct}\n"
                    f"<b>{len(completed)}</b> done / <b>{len(all_tasks)}</b> total\n\n"
                )

                if cat_lines:
                    msg += f"<b>📈 By Category</b>\n{cat_lines}\n"

                msg += f"{sep}\n\n"

                # Due today
                if today_due:
                    msg += f"<b>🔴 Due Today ({len(today_due)})</b>\n"
                    for t in today_due:
                        prog = int(t.get('progress', 0))
                        msg += f"  • {t.get('title')} [{prog}%]\n"
                    msg += "\n"
                else:
                    msg += "✅ <b>Nothing due today!</b>\n\n"

                # Overdue
                if overdue:
                    msg += f"<b>⚫ Overdue ({len(overdue)})</b>\n"
                    for t in overdue[:5]:
                        msg += f"  • {t.get('title')} [{t.get('due_date','')}]\n"
                    if len(overdue) > 5:
                        msg += f"  ... and {len(overdue)-5} more\n"
                    msg += "\n"

                # All pending tasks
                if pending:
                    msg += f"<b>📋 All Pending Tasks ({len(pending)})</b>\n"
                    for t in pending[:10]:
                        prog  = int(t.get('progress', 0))
                        emoji = {'projects':'📂','studies':'📚','labs':'🧪','general':'✅'}.get(t.get('category','general'),'⚪')
                        msg += f"  {emoji} {t.get('title')} [{prog}%]\n"
                    if len(pending) > 10:
                        msg += f"  ... and {len(pending)-10} more\n"
                    msg += "\n"

                # Notes reminder
                if notes:
                    msg += f"<b>📝 Notes to Review ({len(notes)})</b>\n"
                    for n in notes[:3]:
                        content = str(n.get('text',''))
                        msg += f"  📌 {content[:50]}{'...' if len(content)>50 else ''}\n"
                    if len(notes) > 3:
                        msg += f"  ... and {len(notes)-3} more notes\n"
                    msg += "\n"

                msg += f"{sep}\n💡 Use /home to see your full dashboard!"

                send_message(chat_id, msg)
            return {'statusCode': 200, 'body': 'Cron executed'}


        # ─────────────────────────────────────────────
        # TELEGRAM WEBHOOK (POST)
        # ─────────────────────────────────────────────
        if 'body' not in event:
            return {'statusCode': 200, 'body': 'Ping successful'}

        body = event.get('body', '')
        if not body:
            return {'statusCode': 400, 'body': 'Empty body'}

        if event.get('isBase64Encoded'):
            import base64
            body = base64.b64decode(body).decode('utf-8')

        data    = json.loads(body)
        message = data.get('message') or data.get('edited_message')
        if not message:
            return {'statusCode': 200, 'body': 'OK'}

        chat_id = message['chat']['id']
        text    = message.get('text', '')

        # Security check
        allowed = os.environ.get('ALLOWED_CHAT_ID')
        if allowed and str(chat_id) != allowed:
            send_message(chat_id, '🚫 You are not authorized to use this bot.')
            return {'statusCode': 200, 'body': 'OK'}

        if not text:
            send_message(chat_id, '❓ I only understand text. Send /help.')
            return {'statusCode': 200, 'body': 'OK'}

        # ── Check for active conversation session first ────────
        session = db.get_session(chat_id)
        if session and not text.startswith('/'):
            handled = handle_session(chat_id, text, session)
            if handled:
                return {'statusCode': 200, 'body': 'OK'}

        # ── If text is a button label that maps to a session step ──
        # Check if text is a category or "⏭️ No Milestone" or other buttons we expect in sessions
        if session and (text in ('📂 Projects','📚 Studies','🧪 Labs','✅ General', '⏭️ No Milestone') or session.get('state') == 'addtask:choose_mile'):
            handled = handle_session(chat_id, text, session)
            if handled:
                return {'statusCode': 200, 'body': 'OK'}

        # ── Otherwise route as a command ──────────────────────
        if text.startswith('/'):
            handle_command(chat_id, text, event)
        else:
            # Plain text when no session — suggest a command
            send_message(chat_id,
                f"💡 Did you mean to add a task?\nJust send /add and I'll guide you!\n\n"
                f"Send /help to see all commands."
            )

        return {'statusCode': 200, 'body': 'OK'}

    except Exception as e:
        print(f"ERROR: {e}")
        import traceback
        traceback.print_exc()
        return {'statusCode': 500, 'body': str(e)}
