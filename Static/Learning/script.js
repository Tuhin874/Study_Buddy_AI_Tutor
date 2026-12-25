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
   4. ASK A QUESTION - GEMINI AI
========================================= */


// Add Copy buttons to code blocks
function addCopyButtons(container) {

    container.querySelectorAll("pre").forEach((pre) => {

        // Prevent duplicate buttons
        if (pre.querySelector(".copy-btn")) return;

        const btn = document.createElement("button");

        btn.className = "copy-btn";
        btn.type = "button";
        btn.textContent = "Copy";

        btn.addEventListener("click", async () => {

            const code = pre.querySelector("code")?.innerText || "";

            try {

                await navigator.clipboard.writeText(code);

                btn.textContent = "Copied!";

                setTimeout(() => {
                    btn.textContent = "Copy";
                }, 1500);

            } catch (error) {

                console.error("Copy failed:", error);
                btn.textContent = "Copy failed";
            }
        });

        // Place button before code block
        pre.parentNode.insertBefore(btn, pre);

    });
}




// Display Gemini's Markdown answer properly
function displayTutorAnswer(answer) {

    // Convert Markdown into HTML
    const html = marked.parse(answer);

    // Sanitize HTML for security
    const safeHTML = DOMPurify.sanitize(html);

    // Display formatted answer
    answerOutput.innerHTML = safeHTML;

    // Add Copy buttons to code blocks
    addCopyButtons(answerOutput);
}



// Send student's question and preferences to Django
async function generateExplanation(question, prefs) {

    const url = askBtn.dataset.askUrl;

    // Get CSRF token from Ask Question form
    const csrfToken = document.querySelector(
        "#askForm [name='csrfmiddlewaretoken']"
    )?.value;

    if (!url) {
        throw new Error("Ask Tutor URL is missing.");
    }

    if (!csrfToken) {
        throw new Error("CSRF token not found in Ask Question form.");
    }

    const response = await fetch(url, {

        method: "POST",

        headers: {
            "Content-Type": "application/x-www-form-urlencoded",
            "X-CSRFToken": csrfToken
        },

        body: new URLSearchParams({

            question: question,

            subject: prefs.subject,
            level: prefs.level,
            style: prefs.style,
            language: prefs.language,
            background: prefs.background

        })
    });

    const result = await response.json();

    if (!response.ok) {
        throw new Error(result.error || "Something went wrong.");
    }

    return result.answer;
}


// Handle Ask button click
async function handleAsk() {

    const question = questionInput.value.trim();

    if (!question) {
        questionInput.focus();
        return;
    }

    answerOutput.hidden = false;

    answerOutput.textContent =
        "Thinking... Gemini is preparing your explanation.";

    askBtn.disabled = true;
    askBtn.textContent = "Generating...";

    try {

        // Get all sidebar preferences
        const preferences = getPreferences();

        // Get real Gemini answer from Django
        const answer = await generateExplanation(
            question,
            preferences
        );

        // Display answer with copyable code blocks
        displayTutorAnswer(answer);

    } catch (error) {

        answerOutput.textContent = error.message;

        console.error("Ask Tutor Error:", error);

    } finally {

        askBtn.disabled = false;
        askBtn.textContent = "Get Explanation";
    }
}


// Ask button event
askBtn.addEventListener("click", handleAsk);


// Ctrl + Enter shortcut
questionInput.addEventListener("keydown", (event) => {

    if ((event.ctrlKey || event.metaKey) && event.key === "Enter") {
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