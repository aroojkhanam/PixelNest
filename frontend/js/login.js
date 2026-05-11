/* login.js */
document.getElementById('loginForm').addEventListener('submit', async e => {
  e.preventDefault();
  const btn = document.getElementById('submitBtn');
  const alert = document.getElementById('alert');
  btn.disabled = true; btn.textContent = 'Signing in…';
  alert.className = 'alert';
  try {
    const data = await API.login({
      username: document.getElementById('username').value.trim(),
      password: document.getElementById('password').value,
    });
    Auth.setSession(data.token, data.user);
    window.location.href = '/index.html';
  } catch (err) {
    alert.textContent = err.message || 'Invalid credentials';
    alert.className = 'alert error';
    btn.disabled = false; btn.textContent = 'Sign in';
  }
});
