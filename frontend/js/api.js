/* PixelNest — API helper */

const BASE = '/api';

async function _req(method, path, body = null, isForm = false) {
  const headers = {};
  const token = localStorage.getItem('pn_token');
  if (token) headers['Authorization'] = `Bearer ${token}`;
  if (body && !isForm) headers['Content-Type'] = 'application/json';

  const res = await fetch(BASE + path, {
    method,
    headers,
    body: isForm ? body : (body ? JSON.stringify(body) : null),
  });

  if (res.status === 204) return null;

  const data = await res.json().catch(() => ({}));

  if (!res.ok) {
    // Only redirect to login on genuine auth failure
    if (res.status === 401 && data.detail && (
      data.detail.includes('Invalid') ||
      data.detail.includes('expired') ||
      data.detail.includes('not found')
    )) {
      localStorage.removeItem('pn_token');
      localStorage.removeItem('pn_user');
      window.location.href = '/login.html';
    }
    throw { status: res.status, message: data.detail || 'Request failed' };
  }
  return data;
}

const API = {
  // Auth
  register: (d) => _req('POST', '/auth/register', d),
  login:    (d) => _req('POST', '/auth/login', d),
  me:       ()  => _req('GET',  '/auth/me'),

  // Photos
  listPhotos: (page=1, size=12, sort='newest') => _req('GET', `/photos?page=${page}&size=${size}&sort=${sort}`),
  getPhoto:   (id) => _req('GET', `/photos/${id}`),
  uploadPhoto:(form) => _req('POST', '/photos/upload', form, true),
  deletePhoto:(id) => _req('DELETE', `/photos/${id}`),
  myPhotos:   (page=1, size=12) => _req('GET', `/photos/mine?page=${page}&size=${size}`),

  // Comments
  getComments:(pid) => _req('GET', `/comments/${pid}`),
  addComment: (pid, content) => _req('POST', `/comments/${pid}`, { content }),
  delComment: (cid) => _req('DELETE', `/comments/${cid}/delete`),

  // Ratings
  rate: (pid, score) => _req('POST', `/ratings/${pid}`, { score }),

  // Search
  search: (q, page=1) => _req('GET', `/search?q=${encodeURIComponent(q)}&page=${page}`),

  // Admin
  seedAdmin:     () => _req('POST', '/admin/seed'),
  createCreator: (d) => _req('POST', '/admin/creators', d),
  listUsers:     () => _req('GET',  '/admin/users'),
  getStats:      () => _req('GET',  '/admin/stats'),
};
