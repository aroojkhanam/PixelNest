document.getElementById('registerForm').addEventListener('submit', async e => {
  e.preventDefault();
  const btn = document.getElementById('submitBtn');
  const alertEl = document.getElementById('alert');
  btn.disabled = true; btn.textContent = 'Creating…';
  alertEl.className = 'alert';
  try {
    const data = await API.register({
      username: document.getElementById('username').value.trim(),
      display_name: document.getElementById('display_name').value.trim(),
      email: document.getElementById('email').value.trim(),
      password: document.getElementById('password').value,
    });
    Auth.setSession(data.token, data.user);
    window.location.href = '/index.html';
  } catch (err) {
    alertEl.textContent = err.message || 'Registration failed';
    alertEl.className = 'alert error';
    btn.disabled = false; btn.textContent = 'Create account';
  }
});
