// main.js
const messagesEl = document.getElementById('messages');
const inputEl = document.getElementById('input');
const sendBtn = document.getElementById('send');

// Set backend URL — change when deploying. Default local:
const BACKEND_URL = (location.hostname === 'localhost' || location.hostname === '127.0.0.1') 
  ? 'http://127.0.0.1:5000/api/chat' 
  : 'https://your-backend-url/api/chat'; // change for deployment

function addMessage(text, cls='bot') {
  const msg = document.createElement('div');
  msg.className = `msg ${cls === 'user' ? 'user' : ''}`;
  const bubble = document.createElement('div');
  bubble.className = 'bubble';
  bubble.textContent = text;
  msg.appendChild(bubble);
  messagesEl.appendChild(msg);
  messagesEl.scrollTop = messagesEl.scrollHeight;
}

sendBtn.addEventListener('click', send);
inputEl.addEventListener('keydown', (e) => {
  if (e.key === 'Enter' && !e.shiftKey) {
    e.preventDefault();
    send();
  }
});

async function send() {
  const text = inputEl.value.trim();
  if (!text) return;
  addMessage(text, 'user');
  inputEl.value = '';
  addMessage('Enthiran is thinking...', 'bot');
  try {
    const res = await fetch(BACKEND_URL, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ message: text, mode: "hint" })
    });
    const data = await res.json();
    // remove the "thinking" message
    messagesEl.removeChild(messagesEl.lastChild);
    if (data.error) {
      addMessage('Error: ' + data.error, 'bot');
    } else {
      addMessage(data.answer || "No response", 'bot');
    }
  } catch (err) {
    messagesEl.removeChild(messagesEl.lastChild);
    addMessage('Network error: ' + err.message, 'bot');
  }
}
