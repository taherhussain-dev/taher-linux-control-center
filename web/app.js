// Tab switching logic
function switchTab(viewId) {
  document.querySelectorAll('.nav-item').forEach(btn => {
    btn.classList.toggle('active', btn.getAttribute('data-target') === viewId);
  });
  document.querySelectorAll('.view-panel').forEach(panel => {
    panel.classList.toggle('active', panel.id === viewId);
  });
}

// Copy to clipboard helper
function copyInstallCode() {
  const code = document.getElementById('install-cmd').innerText;
  navigator.clipboard.writeText(code).then(() => {
    const btn = document.querySelector('.copy-btn');
    const original = btn.innerText;
    btn.innerText = 'Copied!';
    setTimeout(() => btn.innerText = original, 2000);
  });
}

// Dynamic Mock Metric updates to simulate live Linux system
function simulateLiveMetrics() {
  setInterval(() => {
    const cpuEl = document.getElementById('cpu-val');
    const ramEl = document.getElementById('ram-val');
    const cpuBar = document.getElementById('cpu-bar');
    const ramBar = document.getElementById('ram-bar');

    if (cpuEl && cpuBar) {
      const cpu = Math.floor(18 + Math.random() * 22);
      cpuEl.innerText = `${cpu}%`;
      cpuBar.style.width = `${cpu}%`;
    }

    if (ramEl && ramBar) {
      const ram = (5.1 + Math.random() * 0.4).toFixed(1);
      ramEl.innerText = `${ram} GB`;
      ramBar.style.width = `${(ram / 16 * 100).toFixed(0)}%`;
    }
  }, 2500);
}

// Action simulators
function triggerCleanAction(actionName) {
  const term = document.getElementById('maintenance-log');
  const timestamp = new Date().toLocaleTimeString();
  term.innerHTML += `<br>[${timestamp}] Executing ${actionName}... Done! Freed temporary inodes and cleaned cache.`;
  term.scrollTop = term.scrollHeight;
}

function addMockClipboard() {
  const list = document.getElementById('clipboard-list');
  const input = document.getElementById('clip-input');
  if (!input.value.trim()) return;

  const row = document.createElement('div');
  row.className = 'action-row';
  row.innerHTML = `
    <div class="info">
      <h4>${input.value}</h4>
      <p>Stored in local SQLite database • Just now</p>
    </div>
    <button class="btn-secondary" onclick="this.parentElement.remove()">Delete</button>
  `;
  list.prepend(row);
  input.value = '';
}

document.addEventListener('DOMContentLoaded', () => {
  simulateLiveMetrics();
});
