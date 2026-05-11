/* PixelNest Dashboard - shows creator's actual uploaded photos */
if (!Auth.isCreator()) window.location.href = '/login.html';

const user = Auth.getUser();
if (user) {
  document.getElementById('dashTitle').textContent = `🎨 ${user.display_name || user.username}'s Studio`;
  document.getElementById('dashSub').textContent = `Manage your photos`;
}

let page = 1;

async function loadDash() {
  const grid = document.getElementById('dashGrid');
  grid.innerHTML = '<div class="skeleton"></div>'.repeat(4);

  try {
    const data = await API.myPhotos(page, 12);

    // Update stats from real data
    const totalViews = data.photos.reduce((s, p) => s + (p.view_count || 0), 0);
    const avgRating = data.photos.length
      ? (data.photos.reduce((s, p) => s + (p.avg_rating || 0), 0) / data.photos.length)
      : 0;

    document.getElementById('sTotal').textContent = data.total;
    document.getElementById('sViews').textContent = totalViews;
    document.getElementById('sRating').textContent = avgRating > 0 ? avgRating.toFixed(1) : '—';

    if (!data.photos.length) {
      grid.innerHTML = `<div class="empty-state">
        <div class="empty-icon">📷</div>
        <p>You have no photos yet.</p>
        <a href="upload.html" class="btn btn-primary">Upload your first photo</a>
      </div>`;
      return;
    }

    grid.innerHTML = '';
    data.photos.forEach(p => {
      /* Use actual image URL returned from API */
      const imgSrc = p.thumbnail_url || p.image_url || '';

      const card = document.createElement('div');
      card.className = 'dash-card';
      card.innerHTML = `
        <img src="${imgSrc}" alt="${p.title}"
          onerror="this.style.background='#e9eaec';this.style.minHeight='150px'"/>
        <div class="dash-card-body">
          <div class="dash-card-title">${p.title}</div>
          <div class="dash-card-meta">
            <span>👁 ${p.view_count || 0} views</span>
            <span>⭐ ${p.avg_rating > 0 ? p.avg_rating.toFixed(1) : '—'}</span>
          </div>
        </div>
        <div class="dash-card-overlay">
          <button class="btn btn-outline btn-sm" style="background:rgba(255,255,255,0.9);color:#333"
            onclick="viewPhoto('${p.id}')">View</button>
          <button class="btn btn-danger btn-sm"
            onclick="deletePhoto('${p.id}', this)">Delete</button>
        </div>`;
      grid.appendChild(card);
    });

    // Pagination
    const pg = document.getElementById('pagination');
    if (data.total_pages > 1) {
      pg.innerHTML = `
        <button class="page-btn" ${page<=1?'disabled':''} onclick="changePage(${page-1})">← Prev</button>
        <span class="page-info">Page ${page} of ${data.total_pages}</span>
        <button class="page-btn" ${page>=data.total_pages?'disabled':''} onclick="changePage(${page+1})">Next →</button>`;
    } else {
      pg.innerHTML = '';
    }
  } catch (e) {
    grid.innerHTML = `<div class="empty-state"><div class="empty-icon">⚠️</div><p>Failed to load photos: ${e.message}</p></div>`;
  }
}

function viewPhoto(id) {
  window.location.href = `/index.html#photo-${id}`;
}

async function deletePhoto(id, btn) {
  if (!confirm('Are you sure you want to delete this photo?')) return;
  try {
    await API.deletePhoto(id);
    btn.closest('.dash-card').remove();
    loadDash();
  } catch (e) {
    alert('Delete failed: ' + (e.message || 'unknown error'));
  }
}

function changePage(p) { page = p; loadDash(); window.scrollTo(0, 0); }

loadDash();
