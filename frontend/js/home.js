/* PixelNest Home page */
let currentSort = 'newest';
let currentPage = 1;

function makeCard(p) {
  /* Use actual thumbnail/image URL from API - NO hardcoded fallbacks with fake images */
  const src = p.thumbnail_url || p.image_url || '';
  const rating = p.avg_rating > 0 ? `⭐ ${p.avg_rating.toFixed(1)}` : '—';
  return `
    <div class="photo-card" onclick="openModal('${p.id}')">
      <img class="photo-card-thumb" src="${src}" alt="${p.title}"
        onerror="this.parentElement.style.display='none'"/>
      <div class="photo-card-body">
        <div class="photo-card-title">${p.title}</div>
        <div class="photo-card-foot">
          <span>${p.creator_name || 'Creator'}</span>
          <span class="star-score">${rating}</span>
        </div>
      </div>
    </div>`;
}

async function loadPhotos() {
  const grid = document.getElementById('photoGrid');
  grid.innerHTML = '<div class="skeleton"></div>'.repeat(6);
  try {
    const data = await API.listPhotos(currentPage, 12, currentSort);
    if (!data.photos || !data.photos.length) {
      grid.innerHTML = `<div class="empty-state"><div class="empty-icon">📷</div><p>No photos yet. Creators will post soon!</p></div>`;
      return;
    }
    grid.innerHTML = data.photos.map(makeCard).join('');
    renderPagination('pagination', data.page, data.total_pages, p => { currentPage = p; loadPhotos(); });
  } catch (e) {
    grid.innerHTML = `<div class="empty-state"><div class="empty-icon">⚠️</div><p>Could not load photos. Is the API running?</p></div>`;
  }
}

function renderPagination(elId, page, totalPages, onPageChange) {
  const el = document.getElementById(elId);
  if (!el || totalPages <= 1) { if(el) el.innerHTML=''; return; }
  el.innerHTML = `
    <button class="page-btn" ${page<=1?'disabled':''} onclick="(${onPageChange.toString()})(${page-1})">← Prev</button>
    <span class="page-info">Page ${page} of ${totalPages}</span>
    <button class="page-btn" ${page>=totalPages?'disabled':''} onclick="(${onPageChange.toString()})(${page+1})">Next →</button>`;
}

// Search
function doSearch() {
  const q = document.getElementById('searchInput')?.value?.trim();
  if (q) window.location.href = `/search.html?q=${encodeURIComponent(q)}`;
}

// Sort filter buttons
document.querySelectorAll('.filter-btn').forEach(btn => {
  btn.addEventListener('click', () => {
    document.querySelectorAll('.filter-btn').forEach(b => b.classList.remove('active'));
    btn.classList.add('active');
    currentSort = btn.dataset.sort;
    currentPage = 1;
    loadPhotos();
  });
});

loadPhotos();
