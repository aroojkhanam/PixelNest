/* PixelNest Upload page */
if (!Auth.isCreator()) window.location.href = '/login.html';

const dropzone = document.getElementById('dropzone');
const fileInput = document.getElementById('fileInput');
const dzPreview = document.getElementById('dzPreview');
const dzInner = document.getElementById('dzInner');
const dzFileName = document.getElementById('dzFileName');
let selectedFile = null;

dropzone.addEventListener('click', () => fileInput.click());
dropzone.addEventListener('dragover', e => { e.preventDefault(); dropzone.classList.add('dragging'); });
dropzone.addEventListener('dragleave', () => dropzone.classList.remove('dragging'));
dropzone.addEventListener('drop', e => { e.preventDefault(); dropzone.classList.remove('dragging'); if (e.dataTransfer.files[0]) setFile(e.dataTransfer.files[0]); });
fileInput.addEventListener('change', () => { if (fileInput.files[0]) setFile(fileInput.files[0]); });

function setFile(f) {
  selectedFile = f;
  const url = URL.createObjectURL(f);
  dzPreview.src = url;
  dzPreview.style.display = 'block';
  dzInner.style.display = 'none';
  dzFileName.textContent = `${f.name} (${(f.size/1024/1024).toFixed(1)} MB)`;
  dzFileName.style.display = 'block';
  // Auto-fill title from filename (cleaned up)
  const titleEl = document.getElementById('title');
  if (titleEl && !titleEl.value) {
    titleEl.value = f.name.replace(/\.[^.]+$/, '').replace(/[-_]/g, ' ').replace(/\b\w/g, l => l.toUpperCase());
  }
}

document.getElementById('uploadForm').addEventListener('submit', async e => {
  e.preventDefault();
  if (!selectedFile) { showAlert('Please select a photo first', 'error'); return; }
  const title = document.getElementById('title').value.trim();
  if (!title) { showAlert('Title is required', 'error'); return; }

  const btn = document.getElementById('submitBtn');
  const prog = document.getElementById('uploadProgress');
  const fill = document.getElementById('progFill');
  const label = document.getElementById('progLabel');
  btn.disabled = true;
  prog.style.display = 'block';

  let p = 0;
  const iv = setInterval(() => { p = Math.min(p + 6, 85); fill.style.width = p + '%'; label.textContent = `Uploading… ${p}%`; }, 200);

  const fd = new FormData();
  fd.append('file', selectedFile);
  fd.append('title', title);
  fd.append('caption', document.getElementById('caption').value);
  fd.append('location', document.getElementById('location').value);
  fd.append('people_tagged', document.getElementById('people_tagged').value);

  try {
    await API.uploadPhoto(fd);
    clearInterval(iv);
    fill.style.width = '100%';
    label.textContent = 'Upload complete!';
    showAlert('Photo uploaded successfully! Redirecting…', 'success');
    setTimeout(() => window.location.href = '/dashboard.html', 1200);
  } catch (err) {
    clearInterval(iv);
    prog.style.display = 'none';
    const msg = err.status === 403 ? 'Only creator accounts can upload photos.' : (err.message || 'Upload failed. Please try again.');
    showAlert(msg, 'error');
    btn.disabled = false;
  }
});

function showAlert(msg, type) {
  const el = document.getElementById('alert');
  el.textContent = msg;
  el.className = `alert ${type}`;
}
