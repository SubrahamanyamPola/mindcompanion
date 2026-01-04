async function startCamera() {
  const video = document.getElementById('camera');
  try {
    const stream = await navigator.mediaDevices.getUserMedia({ video:true, audio:false });
    video.srcObject = stream;
    video.style.display = 'block';
    document.getElementById('capture').style.display = 'inline-block';
    document.getElementById('snapshot').style.display = 'block';
  } catch (e) {
    document.getElementById('camera-result').textContent = 'Camera permission denied.';
  }
}

function stopCamera() {
  const video = document.getElementById('camera');
  if (video && video.srcObject) {
    video.srcObject.getTracks().forEach(t => t.stop());
  }
  video.style.display = 'none';
  document.getElementById('capture').style.display = 'none';
  document.getElementById('snapshot').style.display = 'none';
}

function getCookie(name) {
  let cookieValue = null;
  if (document.cookie && document.cookie !== '') {
      const cookies = document.cookie.split(';');
      for (let i = 0; i < cookies.length; i++) {
          const cookie = cookies[i].trim();
          if (cookie.substring(0, name.length + 1) === (name + '=')) {
              cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
              break;
          }
      }
  }
  return cookieValue;
}

window.addEventListener('DOMContentLoaded', () => {
  const toggle = document.getElementById('camera-toggle');
  const captureBtn = document.getElementById('capture');
  const video = document.getElementById('camera');
  const canvas = document.getElementById('snapshot');
  const result = document.getElementById('camera-result');

  if (!toggle) return;

  let on = false;
  toggle.addEventListener('click', () => {
    on = !on;
    if (on) { startCamera(); toggle.textContent='Stop Camera'; }
    else { stopCamera(); toggle.textContent='Camera Mood Check'; }
  });

  captureBtn.addEventListener('click', async () => {
    canvas.width = video.videoWidth; canvas.height = video.videoHeight;
    const ctx = canvas.getContext('2d');
    ctx.drawImage(video, 0, 0);
    const dataUrl = canvas.toDataURL('image/jpeg', 0.8);
    const fd = new FormData();
    fd.append('image_base64', dataUrl);
    const csrftoken = getCookie('csrftoken');
    const r = await fetch('/chat/api/camera-emotion', { method:'POST', body: fd, headers:{'X-CSRFToken': csrftoken}});
    const data = await r.json();
    if (data.emotion) {
      result.textContent = `Camera detected: ${data.emotion} (conf ${Number(data.confidence||0).toFixed(2)})`;
    } else {
      result.textContent = 'Camera analysis error or disabled.';
    }
  });
});
