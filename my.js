const html = document.documentElement;
const styleButtons = document.querySelectorAll('[data-set-style]');
const modeToggle = document.getElementById('modeToggle');
const mobileToggle = document.getElementById('mobileToggle');
const sidebar = document.getElementById('sidebar');
const tabButtons = document.querySelectorAll('.tab-btn');
const panels = document.querySelectorAll('.panel');

const questionInput = document.getElementById('questionInput');
const askBtn = document.getElementById('askBtn');
const answerOutput = document.getElementById('answerOutput');

const quizBtn = document.getElementById('quizBtn');
const quizOutput = document.getElementById('quizOutput');

/* =========================================
   1. THEME & STYLE PERSISTENCE
   ========================================= */
function applyStyle(style) {
  html.setAttribute('data-style', style);
  localStorage.setItem('app-style', style);
  styleButtons.forEach((btn) => {
    btn.classList.toggle('active', btn.dataset.setStyle === style);
  });
}

function applyTheme(theme) {
  html.setAttribute('data-theme', theme);
  localStorage.setItem('app-theme', theme);
  modeToggle.textContent = theme === 'dark' ? '🌙 Dark' : '☀️ Light';
}

applyStyle(localStorage.getItem('app-style') || 'pro');
applyTheme(localStorage.getItem('app-theme') || 'dark');

styleButtons.forEach((btn) => {
  btn.addEventListener('click', () => applyStyle(btn.dataset.setStyle));
});

modeToggle.addEventListener('click', () => {
  const next = html.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
  applyTheme(next);
});