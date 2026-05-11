if (!Auth.isAdmin()) window.location.href = '/index.html';

// ── Stats + Users ──────────────────────────────────────
async function loadStats() {
  try {
    const s = await API.getStats();
    document.getElementById('sPhotos').textContent = s.total_photos;
    document.getElementById('sUsers').textContent = s.total_users;
    document.getElementById('sComments').textContent = s.total_comments;
  } catch(e) {}
}

async function loadUsers() {
  try {
    const users = await API.listUsers();
    const el = document.getElementById('userTable');
    if (!users.length) { el.innerHTML = '<div style="padding:1rem;color:#6b7280;font-size:0.85rem">No users found.</div>'; return; }
    el.innerHTML = `<table class="data-table">
      <thead><tr><th>Username</th><th>Email</th><th>Role</th><th>Joined</th></tr></thead>
      <tbody>${users.map(u => `
        <tr>
          <td><strong>${u.username}</strong></td>
          <td style="color:#6b7280">${u.email}</td>
          <td><span class="badge badge-${u.role}">${u.role}</span></td>
          <td style="color:#6b7280;font-size:0.78rem">${u.created_at ? new Date(u.created_at).toLocaleDateString() : '—'}</td>
        </tr>`).join('')}
      </tbody>
    </table>`;
  } catch(e) {
    document.getElementById('userTable').innerHTML = '<div style="padding:1rem;color:#dc2626">Failed to load users.</div>';
  }
}

// ── Creator form ───────────────────────────────────────
document.getElementById('creatorForm').addEventListener('submit', async e => {
  e.preventDefault();
  const alertEl = document.getElementById('alert');
  alertEl.className = 'alert';
  try {
    await API.createCreator({
      username: document.getElementById('c_user').value.trim(),
      display_name: document.getElementById('c_name').value.trim(),
      email: document.getElementById('c_email').value.trim(),
      password: document.getElementById('c_pass').value,
    });
    alertEl.textContent = '✅ Creator account created successfully!';
    alertEl.className = 'alert success';
    e.target.reset();
    loadUsers(); loadStats();
  } catch (err) {
    alertEl.textContent = err.message || 'Failed to create creator';
    alertEl.className = 'alert error';
  }
});

// ── Upload photo (admin can upload too) ────────────────
const dropzone = document.getElementById('dropzone');
const fileInput = document.getElementById('fileInput');
let selectedFile = null;

dropzone.addEventListener('click', () => fileInput.click());
dropzone.addEventListener('dragover', e => { e.preventDefault(); dropzone.classList.add('dragging'); });
dropzone.addEventListener('dragleave', () => dropzone.classList.remove('dragging'));
dropzone.addEventListener('drop', e => { e.preventDefault(); dropzone.classList.remove('dragging'); if(e.dataTransfer.files[0]) setFile(e.dataTransfer.files[0]); });
fileInput.addEventListener('change', () => { if(fileInput.files[0]) setFile(fileInput.files[0]); });

function setFile(f) {
  selectedFile = f;
  const preview = document.getElementById('dzPreview');
  preview.src = URL.createObjectURL(f);
  preview.style.display = 'block';
  document.getElementById('dzInner').style.display = 'none';
  document.getElementById('dzFileName').textContent = `${f.name} (${(f.size/1024/1024).toFixed(1)} MB)`;
  document.getElementById('dzFileName').style.display = 'block';
  const titleEl = document.getElementById('u_title');
  if (!titleEl.value) titleEl.value = f.name.replace(/\.[^.]+$/, '').replace(/[-_]/g, ' ');
}

document.getElementById('uploadForm').addEventListener('submit', async e => {
  e.preventDefault();
  if (!selectedFile) { showUploadAlert('Please select a photo first', 'error'); return; }
  const title = document.getElementById('u_title').value.trim();
  if (!title) { showUploadAlert('Title is required', 'error'); return; }

  const btn = document.getElementById('uploadBtn');
  const prog = document.getElementById('uploadProgress');
  const fill = document.getElementById('progFill');
  const label = document.getElementById('progLabel');
  btn.disabled = true;
  prog.style.display = 'block';

  let p = 0;
  const iv = setInterval(() => { p = Math.min(p + 7, 85); fill.style.width = p + '%'; label.textContent = `Uploading… ${p}%`; }, 200);

  const fd = new FormData();
  fd.append('file', selectedFile);
  fd.append('title', title);
  fd.append('caption', document.getElementById('u_caption').value);
  fd.append('location', document.getElementById('u_location').value);
  fd.append('people_tagged', document.getElementById('u_people').value);

  try {
    await API.uploadPhoto(fd);
    clearInterval(iv); fill.style.width = '100%'; label.textContent = 'Done!';
    showUploadAlert('✅ Photo uploaded successfully!', 'success');
    e.target.reset();
    selectedFile = null;
    document.getElementById('dzPreview').style.display = 'none';
    document.getElementById('dzInner').style.display = 'block';
    document.getElementById('dzFileName').style.display = 'none';
    prog.style.display = 'none';
    loadStats();
  } catch (err) {
    clearInterval(iv); prog.style.display = 'none';
    showUploadAlert(err.message || 'Upload failed', 'error');
  } finally {
    btn.disabled = false;
  }
});

function showUploadAlert(msg, type) {
  const el = document.getElementById('uploadAlert');
  el.textContent = msg; el.className = `alert ${type}`;
}

// ── Init ───────────────────────────────────────────────
loadStats();
loadUsers();