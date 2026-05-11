/* PixelNest Search page */
const params = new URLSearchParams(window.location.search);
const q = params.get('q') || '';
let page = 1;

if (q) {
  document.getElementById('queryTitle').textContent = `Results for "${q}"`;
  if (document.getElementById('searchInput')) document.getElementById('searchInput').value = q;
}

function doSearch() {
  const val = document.getElementById('searchInput')?.value?.trim();
  if (val) window.location.href = `/search.html?q=${encodeURIComponent(val)}`;
}

function makeCard(p) {
  const src = p.thumbnail_url || p.image_url || '';
  return `
    <div class="photo-card" onclick="openModal('${p.id}')">
      <img class="photo-card-thumb" src="${src}" alt="${p.title}"
        onerror="this.parentElement.style.display='none'"/>
      <div class="photo-card-body">
        <div class="photo-card-title">${p.title}</div>
        <div class="photo-card-foot">
          <span>${p.creator_name || ''}</span>
          <span class="star-score">${p.avg_rating > 0 ? `⭐ ${p.avg_rating.toFixed(1)}` : '—'}</span>
        </div>
      </div>
    </div>`;
}

async function runSearch() {
  const grid = document.getElementById('searchGrid');
  if (!q) {
    grid.innerHTML = `<div class="empty-state"><div class="empty-icon">🔍</div><p>Enter a search term above.</p></div>`;
    return;
  }
  grid.innerHTML = '<div class="skeleton"></div>'.repeat(6);
  try {
    const data = await API.search(q, page);
    document.getElementById('resultCount').textContent = `${data.total} photo${data.total !== 1 ? 's' : ''} found`;
    if (!data.photos.length) {
      grid.innerHTML = `<div class="empty-state"><div class="empty-icon">😔</div><p>No results for "${q}"</p></div>`;
      return;
    }
    grid.innerHTML = data.photos.map(makeCard).join('');

    const pg = document.getElementById('pagination');
    if (data.total_pages > 1) {
      pg.innerHTML = `
        <button class="page-btn" ${page<=1?'disabled':''} onclick="changePage(${page-1})">← Prev</button>
        <span class="page-info">Page ${page} of ${data.total_pages}</span>
        <button class="page-btn" ${page>=data.total_pages?'disabled':''} onclick="changePage(${page+1})">Next →</button>`;
    }
  } catch (e) {
    grid.innerHTML = `<div class="empty-state"><div class="empty-icon">⚠️</div><p>Search failed: ${e.message}</p></div>`;
  }
}

function changePage(p) { page = p; runSearch(); window.scrollTo(0, 0); }

runSearch();
