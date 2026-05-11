/* Shared modal logic - photo detail with comments and ratings */

function closeModal() {
  document.getElementById('modalOverlay')?.classList.remove('open');
}

document.getElementById('modalOverlay')?.addEventListener('click', e => {
  if (e.target === e.currentTarget) closeModal();
});

document.addEventListener('keydown', e => { if (e.key === 'Escape') closeModal(); });

async function openModal(id) {
  const overlay = document.getElementById('modalOverlay');
  const photoEl = document.getElementById('modalPhoto');
  const rightEl = document.getElementById('modalRight');
  overlay.classList.add('open');
  photoEl.src = '';
  rightEl.innerHTML = '<div style="padding:2rem;text-align:center;color:#6b7280">Loading…</div>';

  try {
    const [p, comments] = await Promise.all([API.getPhoto(id), API.getComments(id)]);

    /* --- IMAGE: use actual URL from API --- */
    const imgSrc = p.image_url || p.thumbnail_url || '';
    photoEl.src = imgSrc;
    photoEl.alt = p.title;
    photoEl.onerror = () => { photoEl.style.display = 'none'; };

    /* --- AI tags --- */
    const tags = (p.ai_tags || []);
    const aiHtml = tags.length ? `
      <div class="ai-box">
        <div class="ai-label">🤖 AI Analysis</div>
        <div class="tags-wrap">${tags.map(t => `<span class="ai-tag">${t}</span>`).join('')}</div>
        ${p.ai_caption ? `<div style="font-size:0.72rem;color:#6b7280;margin-top:0.4rem;font-style:italic">"${p.ai_caption}"</div>` : ''}
      </div>` : '';

    /* --- Star rating --- */
    const isLoggedIn = Auth.isLoggedIn();
    const myR = p.my_rating || 0;
    const starsHtml = isLoggedIn ? `
      <div class="star-row" id="starRow">
        ${[1,2,3,4,5].map(i => `<button class="star-btn ${i<=myR?'lit':''}" data-v="${i}" onclick="doRate('${p.id}',${i})">${i<=myR?'★':'☆'}</button>`).join('')}
      </div>
      <div class="rate-hint">Click to rate</div>` : '';

    /* --- Comments list --- */
    const cmtHtml = comments.length
      ? comments.map(c => {
          const sc = c.sentiment === 'positive' ? 's-positive' : c.sentiment === 'negative' ? 's-negative' : 's-neutral';
          const sLabel = c.sentiment || 'neutral';
          return `<div class="comment-item">
            <div class="c-header">
              <span class="c-author">${c.author_name || 'User'}</span>
              <span class="s-badge ${sc}">${sLabel}</span>
            </div>
            <div class="c-text">${c.content}</div>
          </div>`;
        }).join('')
      : '<div class="no-comment">No comments yet. Be the first!</div>';

    const commentInput = isLoggedIn
      ? `<div class="comment-input-row">
           <input type="text" id="cInput" placeholder="Write a comment…"/>
           <button onclick="postComment('${p.id}')">Post</button>
         </div>`
      : `<p style="font-size:0.8rem;color:#6b7280;margin-bottom:0.75rem"><a href="login.html">Sign in</a> to comment</p>`;

    rightEl.innerHTML = `
      <div class="modal-title">${p.title}</div>
      <div class="modal-by">by ${p.creator_name || 'Unknown'} &nbsp;·&nbsp; 👁 ${p.view_count || 0} views</div>
      ${p.caption ? `<div class="modal-caption">${p.caption}</div>` : ''}
      <div class="meta-chips">
        ${p.location ? `<span class="meta-chip">📍 ${p.location}</span>` : ''}
        ${p.people_tagged ? `<span class="meta-chip">👥 ${p.people_tagged}</span>` : ''}
      </div>
      ${aiHtml}
      <div class="rating-widget">
        <div class="rating-summary">
          <span class="rating-big">${p.avg_rating > 0 ? p.avg_rating.toFixed(1) : '—'}</span>
          <span class="rating-small">/ 5 &nbsp;(${p.rating_count || 0} ratings)</span>
        </div>
        ${starsHtml}
      </div>
      <div class="comments-panel">
        <h3>💬 Comments (${comments.length})</h3>
        ${commentInput}
        <div id="cList">${cmtHtml}</div>
      </div>`;
  } catch (e) {
    rightEl.innerHTML = `<div style="padding:2rem;color:#dc2626">Failed to load photo details.</div>`;
  }
}

async function doRate(pid, score) {
  if (!Auth.isLoggedIn()) { window.location.href = '/login.html'; return; }
  try {
    const res = await API.rate(pid, score);
    document.querySelectorAll('#starRow .star-btn').forEach((b, i) => {
      const lit = i < score;
      b.classList.toggle('lit', lit);
      b.textContent = lit ? '★' : '☆';
    });
    document.querySelector('.rating-big').textContent = res.avg_rating.toFixed(1);
    document.querySelector('.rating-small').textContent = `/ 5  (${res.rating_count} ratings)`;
  } catch (e) { alert('Rating failed: ' + (e.message || 'unknown error')); }
}

async function postComment(pid) {
  const input = document.getElementById('cInput');
  const content = (input?.value || '').trim();
  if (!content) return;
  try {
    const c = await API.addComment(pid, content);
    input.value = '';
    const sc = c.sentiment === 'positive' ? 's-positive' : c.sentiment === 'negative' ? 's-negative' : 's-neutral';
    const div = document.createElement('div');
    div.className = 'comment-item';
    div.innerHTML = `<div class="c-header"><span class="c-author">${c.author_name || 'You'}</span><span class="s-badge ${sc}">${c.sentiment || 'neutral'}</span></div><div class="c-text">${c.content}</div>`;
    const list = document.getElementById('cList');
    const noC = list.querySelector('.no-comment');
    if (noC) noC.remove();
    list.prepend(div);
  } catch (e) { alert('Comment failed: ' + (e.message || 'error')); }
}
