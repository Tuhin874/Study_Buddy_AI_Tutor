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
/* =========================================
   2. MOBILE SIDEBAR & TABS
   ========================================= */
mobileToggle.addEventListener('click', () => {
  sidebar.classList.toggle('open');
});

tabButtons.forEach((btn) => {
  btn.addEventListener('click', () => {
    tabButtons.forEach((b) => b.classList.remove('active'));
    panels.forEach((p) => p.classList.remove('active'));
    btn.classList.add('active');
    document.getElementById(`panel-${btn.dataset.tab}`).classList.add('active');
  });
});

/* =========================================
   3. READ SIDEBAR PREFERENCES
   ========================================= */
function getPreferences() {
  return {
    subject: document.getElementById('subject').value,
    level: document.getElementById('level').value,
    style: document.getElementById('style').value,
    language: document.getElementById('language').value,
    background: document.getElementById('background').value,
  };
}
/* =========================================
   4. ASK A QUESTION (Replace with API call)
   ========================================= */
function addCopyButtons(container) {
  container.querySelectorAll('pre').forEach((pre) => {
    const btn = document.createElement('button');
    btn.className = 'copy-btn';
    btn.textContent = 'Copy';
    btn.addEventListener('click', () => {
      const code = pre.querySelector('code')?.innerText || pre.innerText;
      navigator.clipboard.writeText(code);
      btn.textContent = 'Copied!';
      setTimeout(() => (btn.textContent = 'Copy'), 1500);
    });
    pre.appendChild(btn);
  });
}

async function generateExplanation(question, prefs) {
  // Replace this mock block with a fetch() to your backend or Gemini API
  await new Promise((r) => setTimeout(r, 400));

  return `
    <p><strong>Tailored for:</strong> ${prefs.subject} • ${prefs.level} • ${prefs.style} (${prefs.language})</p>
    <p>Here is a clear breakdown for <em>"${question}"</em>:</p>
    <pre><code>def factorial(n):
    if n == 0 or n == 1:
        return 1
    return n * factorial(n - 1)

print(factorial(5))  # Output: 120</code></pre>
    <p>Each recursive call multiplies <code>n</code> by <code>factorial(n - 1)</code> until it hits the base case (<code>0</code> or <code>1</code>).</p>
  `;
}

async function handleAsk() {
  const q = questionInput.value.trim();
  if (!q) {
    questionInput.focus();
    return;
  }
  answerOutput.hidden = false;
  answerOutput.innerHTML = '<p>Thinking...</p>';
  const htmlResult = await generateExplanation(q, getPreferences());
  answerOutput.innerHTML = htmlResult;
  addCopyButtons(answerOutput);
}

askBtn.addEventListener('click', handleAsk);
questionInput.addEventListener('keydown', (e) => {
  if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') {
    handleAsk();
  }
});
/* =========================================
   5. TAKE A QUIZ (Replace with API call)
   ========================================= */
function generateQuizQuestions(prefs) {
  return [
    {
      q: `In ${prefs.subject}, what is the base case for a recursive factorial function?`,
      options: ['n == 0 or n == 1', 'n == -1', 'n == 10', 'No base case needed'],
      answer: 0,
      explanation: 'Stopping at 0 or 1 prevents infinite recursion because 0! = 1 and 1! = 1.',
    },
    {
      q: 'What is the time complexity of a standard iterative factorial loop for n?',
      options: ['O(1)', 'O(log n)', 'O(n)', 'O(n^2)'],
      answer: 2,
      explanation: 'The loop runs once for every integer from 1 to n, making it linear time O(n).',
    },
  ];
}
quizBtn.addEventListener('click', () => {
  const questions = generateQuizQuestions(getPreferences());
  let score = 0;
  let answered = 0;

  quizOutput.innerHTML = '';

  const summary = document.createElement('div');
  summary.className = 'score-summary';

  questions.forEach((item, idx) => {
    const box = document.createElement('div');
    box.className = 'quiz-item';
    box.innerHTML = `<p><strong>Q${idx + 1}:</strong> ${item.q}</p>`;

    const opts = document.createElement('div');
    opts.className = 'quiz-options';

    const feedback = document.createElement('div');
    feedback.className = 'feedback';

    item.options.forEach((text, optIdx) => {
      const btn = document.createElement('button');
      btn.className = 'quiz-opt';
      btn.textContent = text;

      btn.addEventListener('click', () => {
        if (box.dataset.done) return;
        box.dataset.done = 'true';
        answered++;

        if (optIdx === item.answer) {
          btn.classList.add('correct');
          score++;
          feedback.textContent = `✅ Correct! ${item.explanation}`;
        } else {
          btn.classList.add('wrong');
          opts.children[item.answer].classList.add('correct');
          feedback.textContent = `❌ Not quite. ${item.explanation}`;
        }

        if (answered === questions.length) {
          summary.textContent = `Final Score: ${score} / ${questions.length}`;
        }
      });

      opts.appendChild(btn);
    });

    box.appendChild(opts);
    box.appendChild(feedback);
    quizOutput.appendChild(box);
  });

  quizOutput.appendChild(summary);
});