/**
 * PROJECT 3: Serverless API Tester - Frontend JS
 * CodTech Cloud Computing Internship
 * Calls your AWS Lambda REST API (API Gateway → Lambda → DynamoDB)
 */

// Your deployed API Gateway URL (update after deployment)
let API_BASE = localStorage.getItem('apiBase') || '';

// ---- Save API config ----
function saveConfig() {
  const val = document.getElementById('apiBase').value.trim().replace(/\/$/, '');
  API_BASE = val;
  localStorage.setItem('apiBase', val);
  log('CONFIG', `API Base URL set to: ${val}`, 'success');
}

// ---- Load todos from API ----
async function loadTodos() {
  if (!API_BASE) { alert('Please set your API Base URL first'); return; }
  log('GET', `${API_BASE}/todos`, 'method');
  try {
    const res = await fetch(`${API_BASE}/todos`);
    const data = await res.json();
    log('RESPONSE', `${res.status} - ${data.count || 0} todos loaded`, res.ok ? 'success' : 'error');
    renderTodos(data.todos || []);
  } catch (e) {
    log('ERROR', e.message, 'error');
    document.getElementById('todoList').innerHTML = `<div class="empty">Error: ${e.message}<br>Is your API URL correct?</div>`;
  }
}

// ---- Create todo ----
async function createTodo() {
  if (!API_BASE) { alert('Please set your API Base URL first'); return; }
  const title = document.getElementById('newTitle').value.trim();
  const description = document.getElementById('newDesc').value.trim();
  const priority = document.getElementById('newPriority').value;
  if (!title) { alert('Title is required'); return; }

  const body = { title, description, priority };
  log('POST', `/todos → ${JSON.stringify(body)}`, 'method');

  try {
    const res = await fetch(`${API_BASE}/todos`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(body)
    });
    const data = await res.json();
    log('RESPONSE', `${res.status} - ${JSON.stringify(data)}`, res.ok ? 'success' : 'error');
    if (res.ok) {
      document.getElementById('newTitle').value = '';
      document.getElementById('newDesc').value = '';
      loadTodos(); // Refresh list
    }
  } catch (e) { log('ERROR', e.message, 'error'); }
}

// ---- Update todo ----
async function updateTodo() {
  if (!API_BASE) { alert('Please set your API Base URL first'); return; }
  const id = document.getElementById('updateId').value.trim();
  const status = document.getElementById('updateStatus').value;
  if (!id) { alert('Todo ID is required'); return; }

  log('PUT', `/todos/${id} → {status: ${status}}`, 'method');

  try {
    const res = await fetch(`${API_BASE}/todos/${id}`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ status })
    });
    const data = await res.json();
    log('RESPONSE', `${res.status} - ${JSON.stringify(data)}`, res.ok ? 'success' : 'error');
    if (res.ok) loadTodos();
  } catch (e) { log('ERROR', e.message, 'error'); }
}

// ---- Delete todo ----
async function deleteTodo() {
  if (!API_BASE) { alert('Please set your API Base URL first'); return; }
  const id = document.getElementById('deleteId').value.trim();
  if (!id) { alert('Todo ID is required'); return; }
  if (!confirm(`Delete todo ${id}?`)) return;

  log('DELETE', `/todos/${id}`, 'method');

  try {
    const res = await fetch(`${API_BASE}/todos/${id}`, { method: 'DELETE' });
    const data = await res.json();
    log('RESPONSE', `${res.status} - ${JSON.stringify(data)}`, res.ok ? 'success' : 'error');
    if (res.ok) loadTodos();
  } catch (e) { log('ERROR', e.message, 'error'); }
}

// ---- Render todos in the list ----
function renderTodos(todos) {
  const container = document.getElementById('todoList');
  if (!todos.length) {
    container.innerHTML = '<div class="empty">No todos found. Create one!</div>';
    return;
  }
  container.innerHTML = todos.map(t => `
    <div class="todo-item priority-${t.priority || 'medium'}">
      <div class="todo-title">
        ${escapeHtml(t.title)}
        <span class="status-badge status-${t.status.replace(' ','-')}">${t.status}</span>
      </div>
      ${t.description ? `<div style="font-size:0.85rem;color:#6c7086;margin:0.3rem 0">${escapeHtml(t.description)}</div>` : ''}
      <div class="todo-meta">Priority: ${t.priority} | Created: ${new Date(t.createdAt).toLocaleString()}</div>
      <div class="todo-id">ID: ${t.id}</div>
    </div>
  `).join('');
}

// ---- Log API calls ----
function log(method, message, type) {
  const logArea = document.getElementById('responseLog');
  const time = new Date().toLocaleTimeString();
  const entry = document.createElement('div');
  entry.className = 'log-entry';
  entry.innerHTML = `<span class="muted">[${time}]</span> <span class="${type}">[${method}]</span> ${escapeHtml(message)}`;
  logArea.appendChild(entry);
  logArea.scrollTop = logArea.scrollHeight;
}

function clearLog() {
  document.getElementById('responseLog').innerHTML = '<span class="muted">// Log cleared</span>';
}

function escapeHtml(s) {
  return String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
}

// Load saved API URL
if (API_BASE) document.getElementById('apiBase').value = API_BASE;