// ============================================================
// app.js — Smart Task Manager Dashboard
// Menghubungkan frontend ke REST API FastAPI backend
// ============================================================

const API      = `http://${window.location.hostname}:8000/api/v1`;
const token    = localStorage.getItem('stm_token');
const username = localStorage.getItem('stm_username');

// ── State ────────────────────────────────────────────────────
let allTasks       = [];
let activeCategory = 'all';
let activePriority = 'all';
let searchKeyword  = '';
let deleteTargetId = null;
let editTargetId   = null;

// ── Guard: redirect jika belum login ────────────────────────
if (!token) window.location.href = 'login.html';


// ── Init ─────────────────────────────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
  initUser();
  loadTasks();

  // Submit textarea dengan Ctrl+Enter
  document.getElementById('task-input').addEventListener('keydown', e => {
    if (e.key === 'Enter' && e.ctrlKey) handleAddTask();
  });
});


// ── User info ────────────────────────────────────────────────
function initUser() {
  if (!username) return;
  const initials = username.slice(0, 2).toUpperCase();
  document.getElementById('sidebar-avatar').textContent   = initials;
  document.getElementById('sidebar-username').textContent = username;
}


// ── API helper ───────────────────────────────────────────────
async function apiFetch(path, options = {}) {
  const res = await fetch(`${API}${path}`, {
    ...options,
    headers: {
      'Content-Type': 'application/json',
      'token': token,
      ...(options.headers || {}),
    },
  });

  // Token expired / tidak valid
  if (res.status === 401) {
    localStorage.clear();
    window.location.href = 'login.html';
    return;
  }

  return res;
}


// ── Load semua task ──────────────────────────────────────────
async function loadTasks() {
  showLoading(true);
  try {
    const res  = await apiFetch('/tasks');
    const data = await res.json();

    if (!res.ok) throw new Error(data.detail || 'Gagal memuat tugas');

    allTasks = data.tasks || [];
    updateStats();
    renderTasks();

  } catch (e) {
    showLoading(false);
    showEmptyState(true, '⚠️ Gagal memuat tugas. Pastikan server berjalan.');
  }
}


// ── Tambah task + prediksi NLP ───────────────────────────────
async function handleAddTask() {
  const input = document.getElementById('task-input');
  const text  = input.value.trim();

  hideAlert('alert-predict-error');

  if (!text) {
    showAlert('alert-predict-error', 'Deskripsi tugas tidak boleh kosong.');
    input.focus();
    return;
  }
  if (text.length < 5) {
    showAlert('alert-predict-error', 'Deskripsi tugas terlalu pendek. Minimal 5 karakter.');
    input.focus();
    return;
  }

  setPredictLoading(true);

  try {
    const res  = await apiFetch('/tasks', {
      method: 'POST',
      body: JSON.stringify({ deskripsi: text }),
    });
    const data = await res.json();

    if (!res.ok) {
      showAlert('alert-predict-error', data.detail || 'Gagal menyimpan tugas.');
      return;
    }

    input.value = '';
    input.style.height = '';

    // Tambahkan ke state lokal tanpa reload penuh
    allTasks.unshift(data);
    updateStats();
    renderTasks();

  } catch (e) {
    showAlert('alert-predict-error', 'Tidak dapat terhubung ke server.');
  } finally {
    setPredictLoading(false);
  }
}


// ── Toggle status selesai ────────────────────────────────────
async function toggleDone(taskId, currentStatus) {
  const newStatus = !currentStatus;

  // Optimistic update — langsung ubah UI sebelum konfirmasi server
  const idx = allTasks.findIndex(t => t.id === taskId);
  if (idx !== -1) {
    allTasks[idx].is_done = newStatus;
    updateStats();
    renderTasks();
  }

  try {
    const res = await apiFetch(`/tasks/${taskId}`, {
      method: 'PATCH',
      body: JSON.stringify({ is_done: newStatus }),
    });

    if (!res.ok) {
      // Rollback jika gagal
      if (idx !== -1) allTasks[idx].is_done = currentStatus;
      updateStats();
      renderTasks();
    }

  } catch (e) {
    // Rollback
    if (idx !== -1) allTasks[idx].is_done = currentStatus;
    updateStats();
    renderTasks();
  }
}


// ── Edit task ─────────────────────────────────────────────────
function openEditModal(taskId, desc) {
  editTargetId = taskId;
  document.getElementById('edit-input').value = desc;
  document.getElementById('edit-preview').style.display = 'none';
  document.getElementById('alert-edit-error').classList.remove('show');
  document.getElementById('modal-edit').style.display = 'flex';
  setTimeout(() => document.getElementById('edit-input').focus(), 100);
}

function closeEditModal() {
  editTargetId = null;
  document.getElementById('modal-edit').style.display = 'none';
}

async function confirmEdit() {
  const text = document.getElementById('edit-input').value.trim();
  document.getElementById('alert-edit-error').classList.remove('show');

  if (!text || text.length < 5) {
    const el = document.getElementById('alert-edit-error');
    document.getElementById('alert-edit-error-text').textContent = 'Deskripsi minimal 5 karakter.';
    el.classList.add('show');
    return;
  }

  // Loading state
  document.getElementById('btn-save-edit').disabled = true;
  document.getElementById('spinner-edit').classList.add('show');
  document.getElementById('icon-edit').style.display = 'none';
  document.getElementById('text-edit').textContent = 'Memproses...';

  try {
    // 1. Hapus task lama
    await apiFetch(`/tasks/${editTargetId}`, { method: 'DELETE' });

    // 2. Buat task baru dengan deskripsi yang diedit
    const res  = await apiFetch('/tasks', {
      method: 'POST',
      body: JSON.stringify({ deskripsi: text }),
    });
    const data = await res.json();

    if (!res.ok) {
      document.getElementById('alert-edit-error-text').textContent = data.detail || 'Gagal menyimpan.';
      document.getElementById('alert-edit-error').classList.add('show');
      return;
    }

    // 3. Tampilkan preview sebentar lalu tutup modal
    const confKat  = Math.round(data.confidence_kategori  * 100);
    const confPrio = Math.round(data.confidence_prioritas * 100);
    const badgeClass = { Tinggi: 'badge-red', Sedang: 'badge-amber', Rendah: 'badge-green' }[data.prioritas] || 'badge-gray';

    document.getElementById('preview-kategori').textContent = data.kategori;
    document.getElementById('preview-prioritas').className  = `badge ${badgeClass}`;
    document.getElementById('preview-prioritas').textContent = data.prioritas;
    document.getElementById('preview-conf').textContent     = `${confKat}% · ${confPrio}%`;
    document.getElementById('edit-preview').style.display   = 'block';

    // Update state lokal
    allTasks = allTasks.filter(t => t.id !== editTargetId);
    allTasks.unshift(data);
    updateStats();
    renderTasks();

    setTimeout(() => closeEditModal(), 1500);

  } catch (e) {
    document.getElementById('alert-edit-error-text').textContent = 'Tidak dapat terhubung ke server.';
    document.getElementById('alert-edit-error').classList.add('show');
  } finally {
    document.getElementById('btn-save-edit').disabled = false;
    document.getElementById('spinner-edit').classList.remove('show');
    document.getElementById('icon-edit').style.display = 'inline';
    document.getElementById('text-edit').textContent   = 'Prediksi Ulang & Simpan';
  }
}

// Tutup modal edit jika klik backdrop
document.getElementById('modal-edit').addEventListener('click', e => {
  if (e.target === e.currentTarget) closeEditModal();
});


// ── Hapus task ───────────────────────────────────────────────
function openDeleteModal(taskId, desc) {
  deleteTargetId = taskId;
  document.getElementById('modal-delete-desc').textContent =
    `"${desc.length > 60 ? desc.slice(0, 60) + '...' : desc}"`;
  document.getElementById('modal-delete').style.display = 'flex';
}

function closeDeleteModal() {
  deleteTargetId = null;
  document.getElementById('modal-delete').style.display = 'none';
}

async function confirmDelete() {
  if (!deleteTargetId) return;

  document.getElementById('btn-confirm-delete').disabled = true;
  document.getElementById('spinner-delete').classList.add('show');
  document.getElementById('text-delete').style.display = 'none';

  try {
    const res = await apiFetch(`/tasks/${deleteTargetId}`, { method: 'DELETE' });

    if (res.ok) {
      allTasks = allTasks.filter(t => t.id !== deleteTargetId);
      updateStats();
      renderTasks();
      closeDeleteModal();
    }

  } catch (e) {
    console.error('Gagal hapus task:', e);
  } finally {
    document.getElementById('btn-confirm-delete').disabled = false;
    document.getElementById('spinner-delete').classList.remove('show');
    document.getElementById('text-delete').style.display = 'inline';
  }
}

// Tutup modal jika klik backdrop
document.getElementById('modal-delete').addEventListener('click', e => {
  if (e.target === e.currentTarget) closeDeleteModal();
});


// ── Filter sidebar (kategori) ────────────────────────────────
function setFilter(category) {
  activeCategory = category;

  // Update nav aktif
  document.querySelectorAll('.nav-item').forEach(btn => btn.classList.remove('active'));
  event.currentTarget.classList.add('active');

  // Update judul topbar
  const titles = {
    all: 'Dashboard Tugas', done: 'Tugas Selesai',
    'Tugas Kuliah': 'Tugas Kuliah', Praktikum: 'Praktikum',
    Ujian: 'Ujian', Organisasi: 'Organisasi',
  };
  document.getElementById('topbar-title').textContent = titles[category] || 'Dashboard';

  renderTasks();
}


// ── Filter chip (prioritas) ──────────────────────────────────
function setPriorityFilter(priority) {
  activePriority = priority;
  document.querySelectorAll('.filter-chip').forEach(c => c.classList.remove('active'));
  document.getElementById(`chip-${priority}`).classList.add('active');
  renderTasks();
}


// ── Search ───────────────────────────────────────────────────
function handleSearch(value) {
  searchKeyword = value.toLowerCase().trim();
  renderTasks();
}



function renderTasks() {
  showLoading(false);

  let filtered = [...allTasks];

  // Filter kategori
  if (activeCategory === 'done') {
    filtered = filtered.filter(t => t.is_done);
  } else if (activeCategory !== 'all') {
    filtered = filtered.filter(t => t.kategori === activeCategory);
  }

  // Filter prioritas
  if (activePriority !== 'all') {
    filtered = filtered.filter(t => t.prioritas === activePriority);
  }

  // Filter pencarian
  if (searchKeyword) {
    filtered = filtered.filter(t =>
      t.deskripsi.toLowerCase().includes(searchKeyword) ||
      t.kategori.toLowerCase().includes(searchKeyword) ||
      t.prioritas.toLowerCase().includes(searchKeyword)
    );
  }

  // Urutkan: belum selesai dulu, lalu prioritas Tinggi > Sedang > Rendah
  const priorityOrder = { Tinggi: 0, Sedang: 1, Rendah: 2 };
  filtered.sort((a, b) => {
    if (a.is_done !== b.is_done) return a.is_done ? 1 : -1;
    return (priorityOrder[a.prioritas] ?? 3) - (priorityOrder[b.prioritas] ?? 3);
  });

  const listEl = document.getElementById('task-list');
  listEl.innerHTML = '';

  if (filtered.length === 0) {
    showEmptyState(true);
    return;
  }

  showEmptyState(false);
  filtered.forEach(task => listEl.appendChild(createTaskCard(task)));
}


// ── Buat elemen card task ────────────────────────────────────
function createTaskCard(task) {
  const priorityClass = {
    Tinggi: 'priority-tinggi',
    Sedang: 'priority-sedang',
    Rendah: 'priority-rendah',
  }[task.prioritas] || '';

  const badgeClass = {
    Tinggi: 'badge-red',
    Sedang: 'badge-amber',
    Rendah: 'badge-green',
  }[task.prioritas] || 'badge-gray';

  const categoryIcon = {
    'Tugas Kuliah': 'ti-book',
    'Praktikum':   'ti-flask',
    'Ujian':       'ti-writing',
    'Organisasi':  'ti-users',
  }[task.kategori] || 'ti-file';

  const confKat  = Math.round(task.confidence_kategori  * 100);
  const confPrio = Math.round(task.confidence_prioritas * 100);
  const lowConf  = confKat < 70 || confPrio < 70;
  const dateStr  = task.created_at
    ? new Date(task.created_at).toLocaleDateString('id-ID', { day:'numeric', month:'short', year:'numeric', hour:'2-digit', minute:'2-digit' })
    : '';

  const el = document.createElement('div');
  el.className = `task-item ${priorityClass} ${task.is_done ? 'done' : ''} fade-in`;
  el.dataset.id = task.id;

  el.innerHTML = `
    <button
      class="task-checkbox ${task.is_done ? 'checked' : ''}"
      onclick="toggleDone(${task.id}, ${task.is_done})"
      title="${task.is_done ? 'Tandai belum selesai' : 'Tandai selesai'}"
      aria-label="${task.is_done ? 'Tandai belum selesai' : 'Tandai selesai'}"
    >${task.is_done ? '<i class="ti ti-check" aria-hidden="true"></i>' : ''}</button>

    <div class="task-body">
      <div class="task-desc-text">${escHtml(task.deskripsi)}</div>
      <div class="task-meta">
        <span class="badge badge-purple">
          <i class="ti ${categoryIcon}" style="font-size:10px" aria-hidden="true"></i>
          ${escHtml(task.kategori)}
        </span>
        <span class="badge ${badgeClass}">${escHtml(task.prioritas)}</span>
        ${task.is_done ? '<span class="badge badge-green"><i class="ti ti-check" style="font-size:10px"></i> Selesai</span>' : ''}
      </div>

      <div class="confidence-bar-wrap">
        <div class="confidence-label">
          Keyakinan model — Kategori: ${confKat}% · Prioritas: ${confPrio}%
          ${lowConf ? '<span style="color:var(--red);font-weight:600;margin-left:6px"><i class="ti ti-alert-triangle" style="font-size:10px"></i> Keyakinan rendah — pertimbangkan edit</span>' : ''}
        </div>
        <div style="display:flex;gap:6px;align-items:center">
          <div class="confidence-bar" title="Confidence kategori ${confKat}%">
            <div class="confidence-fill" style="width:${confKat}%;background:${confKat < 70 ? 'var(--red)' : 'var(--purple)'}"></div>
          </div>
          <div class="confidence-bar" style="opacity:.6" title="Confidence prioritas ${confPrio}%">
            <div class="confidence-fill" style="width:${confPrio}%;background:${confPrio < 70 ? 'var(--red)' : 'var(--purple)'}"></div>
          </div>
        </div>
      </div>

      ${dateStr ? `<div class="task-time"><i class="ti ti-clock" style="font-size:11px;vertical-align:-1px;margin-right:3px" aria-hidden="true"></i>${dateStr}</div>` : ''}
    </div>

    <div class="task-actions-row">
      <button
        class="btn-icon"
         onclick="openEditModal(${task.id}, decodeURIComponent('${encodeURIComponent(task.deskripsi)}'))"
        title="Edit tugas"
        aria-label="Edit tugas"
        style="${task.is_done ? 'opacity:.4;pointer-events:none' : ''}"
      ><i class="ti ti-pencil" aria-hidden="true"></i></button>
      <button
        class="btn-icon"
        onclick="openDeleteModal(${task.id}, decodeURIComponent('${encodeURIComponent(task.deskripsi)}'))"
        title="Hapus tugas"
        aria-label="Hapus tugas"
      ><i class="ti ti-trash" aria-hidden="true"></i></button>
    </div>
  `;

  return el;
}


// ── Update statistik ─────────────────────────────────────────
function updateStats() {
  const total   = allTasks.length;
  const done    = allTasks.filter(t => t.is_done).length;
  const pending = total - done;
  const high    = allTasks.filter(t => t.prioritas === 'Tinggi' && !t.is_done).length;

  document.getElementById('stat-total').textContent   = total;
  document.getElementById('stat-done').textContent    = done;
  document.getElementById('stat-pending').textContent = pending;
  document.getElementById('stat-high').textContent    = high;
}


// ── Mobile Navigation ────────────────────────────────────────
function setFilterMobile(category, btn) {
  // Update bottom nav aktif
  document.querySelectorAll('.bottom-nav-item').forEach(b => b.classList.remove('active'));
  btn.classList.add('active');

  // Sinkron dengan sidebar desktop
  activeCategory = category;
  const titles = {
    all: 'Dashboard Tugas', done: 'Tugas Selesai',
    'Tugas Kuliah': 'Tugas Kuliah', Praktikum: 'Praktikum',
    Ujian: 'Ujian', Organisasi: 'Organisasi',
  };
  document.getElementById('topbar-title').textContent = titles[category] || 'Dashboard';
  renderTasks();
}

function closeSidebar() {
  document.getElementById('sidebar-overlay').classList.remove('show');
  document.querySelector('.sidebar').style.transform = 'translateX(-100%)';
}



async function handleLogout() {
  try {
    await apiFetch(`/auth/logout?token=${token}`, { method: 'POST' });
  } catch (_) {}
  localStorage.clear();
  window.location.href = 'login.html';
}


// ── UI helpers ───────────────────────────────────────────────
function showLoading(show) {
  document.getElementById('loading-tasks').style.display = show ? 'block' : 'none';
  document.getElementById('task-list').style.display     = show ? 'none'  : 'flex';
}

function showEmptyState(show, msg) {
  const el = document.getElementById('empty-state');
  el.style.display = show ? 'block' : 'none';
  if (msg) el.querySelector('p:last-child').textContent = msg;
}

function setPredictLoading(loading) {
  document.getElementById('btn-predict').disabled                    = loading;
  document.getElementById('spinner-predict').classList.toggle('show', loading);
  document.getElementById('icon-predict').style.display             = loading ? 'none' : 'inline';
  document.getElementById('text-predict').textContent               = loading ? 'Memproses...' : 'Prediksi & Simpan';
}

function showAlert(id, msg) {
  const el = document.getElementById(id);
  const textEl = document.getElementById(`${id}-text`);
  if (textEl) textEl.textContent = msg;
  el.classList.add('show');
  setTimeout(() => el.classList.remove('show'), 5000);
}

function hideAlert(id) {
  document.getElementById(id)?.classList.remove('show');
}

function escHtml(str) {
  return String(str)
    .replace(/&/g,'&amp;').replace(/</g,'&lt;')
    .replace(/>/g,'&gt;').replace(/"/g,'&quot;');
}

function escAttr(str) {
  return String(str).replace(/'/g, "\\'").replace(/"/g, '&quot;');
}