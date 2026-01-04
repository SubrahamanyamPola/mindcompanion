// static/js/chat.js

function appendBubble(text, cls) {
  const log = document.getElementById('chat-log');
  const div = document.createElement('div');
  div.className = 'bubble ' + cls;
  div.textContent = text;
  log.appendChild(div);
  log.scrollTop = log.scrollHeight;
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
  const form = document.getElementById('chat-form');
  if (!form) return;

  form.addEventListener('submit', async (e) => {
    e.preventDefault();

    const input = document.getElementById('chat-input');
    const text = (input.value || '').trim();
    if (!text) return;

    // Show user's message immediately
    appendBubble(text, 'user');

    // Build payload BEFORE clearing the input
    const fd = new FormData();
    fd.append('text', text);

    // CSRF from cookie or hidden input
    const csrftoken =
      getCookie('csrftoken') ||
      (document.querySelector('input[name=csrfmiddlewaretoken]') || {}).value ||
      '';

    try {
      const r = await fetch(form.action, {
        method: 'POST',
        body: fd,
        headers: { 'X-CSRFToken': csrftoken },
        credentials: 'same-origin',
      });

      // Clear the box only after the request is sent
      input.value = '';

      // If Django redirected us to login (not logged in)
      if (r.redirected && r.url.includes('/accounts/login')) {
        appendBubble('Please log in to chat.', 'bot');
        return;
      }

      if (!r.ok) {
        const t = await r.text().catch(() => '');
        console.error('Server error:', r.status, t);
        appendBubble('Sorry — server error ' + r.status, 'bot');
        return;
      }

      let data = {};
      try {
        data = await r.json();
      } catch (_) {
        appendBubble('Sorry — response was not JSON.', 'bot');
        return;
      }

      if (data.reply) {
        const conf = Number(data.confidence || 0).toFixed(2);
        appendBubble(`${data.reply}\n(${data.detected_text_emotion}, conf ${conf})`, 'bot');
      } else if (data.error) {
        appendBubble('Error: ' + data.error, 'bot');
      } else {
        appendBubble('Sorry — an error occurred.', 'bot');
      }
    } catch (err) {
      console.error(err);
      appendBubble('Sorry — network/JSON error.', 'bot');
    }
  });
});
