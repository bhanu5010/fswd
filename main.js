
const sidebar = document.getElementById('sidebar');
const mainWrapper = document.getElementById('mainWrapper');
const toggleBtn = document.getElementById('sidebarToggle');
const overlay = document.getElementById('sidebarOverlay');

function isMobile() { return window.innerWidth < 992; }

if (toggleBtn) {
  toggleBtn.addEventListener('click', () => {
    if (isMobile()) {
      sidebar.classList.toggle('mobile-open');
      overlay.classList.toggle('active');
    } else {
      sidebar.classList.toggle('collapsed');
      mainWrapper.classList.toggle('expanded');
    }
  });
}

if (overlay) {
  overlay.addEventListener('click', () => {
    sidebar.classList.remove('mobile-open');
    overlay.classList.remove('active');
  });
}

function animateRing(id, score) {
  const ring = document.getElementById(id);
  if (!ring) return;
  const circumference = 314;
  const offset = circumference - (score / 100) * circumference;
  setTimeout(() => { ring.style.strokeDashoffset = offset; }, 100);
}

// drag and drop keliye hai 
function initUploadZone(zoneId, inputId) {
  const zone = document.getElementById(zoneId);
  const input = document.getElementById(inputId);
  if (!zone || !input) return;

  zone.addEventListener('click', () => input.click());

  zone.addEventListener('dragover', e => {
    e.preventDefault();
    zone.classList.add('dragover');
  });
  zone.addEventListener('dragleave', () => zone.classList.remove('dragover'));
  zone.addEventListener('drop', e => {
    e.preventDefault();
    zone.classList.remove('dragover');
    if (e.dataTransfer.files.length) {
      input.files = e.dataTransfer.files;
      updateZoneLabel(zone, e.dataTransfer.files[0].name);
    }
  });

  input.addEventListener('change', () => {
    if (input.files.length) updateZoneLabel(zone, input.files[0].name);
  });
}

function updateZoneLabel(zone, name) {
  const p = zone.querySelector('p');
  if (p) {
    p.innerHTML = `<strong>${name}</strong> selected — ready to upload`;
    zone.style.borderColor = 'var(--blue)';
    zone.style.background = 'var(--blue-light)';
  }
}

//  Camera Page
let stream = null;

function startCamera() {
  const video = document.getElementById('cameraVideo');
  const msg = document.getElementById('cameraMsg');
  if (!video) return;

  navigator.mediaDevices.getUserMedia({ video: true, audio: false })
    .then(s => {
      stream = s;
      video.srcObject = s;
      video.style.display = 'block';
      video.play();
      if (msg) msg.style.display = 'none';
      document.getElementById('captureBtn')?.removeAttribute('disabled');
      document.getElementById('stopBtn')?.removeAttribute('disabled');
    })
    .catch(err => {
      alert('Camera access denied or not available: ' + err.message);
    });
}

function stopCamera() {
  if (stream) {
    stream.getTracks().forEach(t => t.stop());
    stream = null;
  }
  const video = document.getElementById('cameraVideo');
  const msg = document.getElementById('cameraMsg');
  if (video) { video.srcObject = null; video.style.display = 'none'; }
  if (msg) msg.style.display = 'flex';
  document.getElementById('captureBtn')?.setAttribute('disabled', '');
  document.getElementById('stopBtn')?.setAttribute('disabled', '');
}

function captureFrame() {
  const video = document.getElementById('cameraVideo');
  const canvas = document.getElementById('captureCanvas');
  if (!video || !canvas || !stream) return;

  canvas.width = video.videoWidth;
  canvas.height = video.videoHeight;
  canvas.getContext('2d').drawImage(video, 0, 0);

  canvas.toBlob(blob => {
    const fd = new FormData();
    const name = `capture_${Date.now()}.jpg`;
    fd.append('file', blob, name);
    fetch('/camera/upload', { method: 'POST', body: fd })
      .then(r => { if (r.redirected) window.location.href = r.url; })
      .catch(() => window.location.reload());
  }, 'image/jpeg', 0.92);
}

document.addEventListener('DOMContentLoaded', () => {
  document.querySelectorAll('.flash-alert').forEach(el => {
    setTimeout(() => {
      const bsAlert = bootstrap.Alert.getOrCreateInstance(el);
      bsAlert?.close();
    }, 5000);
  });

  initUploadZone('reportUploadZone', 'reportFileInput');
  initUploadZone('cameraUploadZone', 'cameraFileInput');

  document.querySelectorAll('[data-ring-score]').forEach(el => {
    animateRing(el.id, parseInt(el.dataset.ringScore));
  });

  document.querySelectorAll('[data-bs-toggle="tooltip"]').forEach(el => {
    new bootstrap.Tooltip(el, { trigger: 'hover' });
  });
});
