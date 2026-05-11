/* PixelNest Auth + Sidebar renderer */
const Auth = {
  getUser: () => { try { return JSON.parse(localStorage.getItem('pn_user')); } catch { return null; } },
  getToken: () => localStorage.getItem('pn_token'),
  setSession: (token, user) => { localStorage.setItem('pn_token', token); localStorage.setItem('pn_user', JSON.stringify(user)); },
  clearSession: () => { localStorage.removeItem('pn_token'); localStorage.removeItem('pn_user'); },
  isLoggedIn: () => !!localStorage.getItem('pn_token'),
  isCreator: () => { const u = Auth.getUser(); return u && (u.role === 'creator' || u.role === 'admin'); },
  isAdmin: () => { const u = Auth.getUser(); return u && u.role === 'admin'; },
};

function logout() { Auth.clearSession(); window.location.href = '/index.html'; }

function toggleSidebar() {
  document.getElementById('sidebar')?.classList.toggle('open');
}

function renderSidebarAuth() {
  const el = document.getElementById('sidebarAuth');
  if (!el) return;
  const user = Auth.getUser();
  if (!Auth.isLoggedIn() || !user) {
    el.innerHTML = `
      <a href="login.html" class="sidebar-link"><span class="ico">🔑</span> Sign in</a>
      <a href="register.html" class="sidebar-link"><span class="ico">✨</span> Join Free</a>`;
  } else {
    let html = `<div style="padding:0.4rem 1rem;font-size:0.75rem;color:rgba(255,255,255,0.4)">${user.display_name || user.username}</div>`;
    if (Auth.isAdmin()) html += `<a href="admin.html" class="sidebar-link"><span class="ico">⚙️</span> Admin</a>`;
    html += `<button onclick="logout()" class="sidebar-link" style="background:none;border:none;cursor:pointer;width:100%;text-align:left;color:inherit;font-size:0.85rem"><span class="ico">🚪</span> Sign out</button>`;
    el.innerHTML = html;
  }
}

function renderTopbarRight() {
  const el = document.getElementById('topbarRight');
  if (!el) return;
  const user = Auth.getUser();
  if (!Auth.isLoggedIn() || !user) {
    el.innerHTML = `<a href="login.html" class="btn btn-outline btn-sm">Sign in</a><a href="register.html" class="btn btn-primary btn-sm">Join</a>`;
  } else {
    const init = (user.display_name || user.username || '?')[0].toUpperCase();
    el.innerHTML = `<div class="topbar-user"><div class="user-avatar">${init}</div><span>${user.display_name || user.username}</span></div>`;
  }
}

document.addEventListener('DOMContentLoaded', () => {
  renderSidebarAuth();
  renderTopbarRight();
});
