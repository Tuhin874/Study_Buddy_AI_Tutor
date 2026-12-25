// =========================================
// 1. GLOBAL ELEMENTS
// =========================================

const html = document.documentElement;
const styleButtons = document.querySelectorAll('[data-set-style]');
const modeToggle = document.getElementById('modeToggle');
const mobileToggle = document.getElementById('mobileToggle');
const sidebar = document.getElementById('sidebar');
const tabButtons = document.querySelectorAll('.tab-btn');
const panels = document.querySelectorAll('.panel');


// =========================================
// 2. CHAT ELEMENTS
// =========================================

const askForm = document.getElementById("askForm");
const questionInput = document.getElementById("questionInput");
const chatMessages = document.getElementById("chatMessages");
const askBtn = document.getElementById("askBtn");
const welcomeScreen = document.getElementById("welcomeScreen");
const newChatBtn = document.getElementById("newChatBtn");


// =========================================
// 3. THEME SWITCHER
// =========================================

styleButtons.forEach(button => {
    button.addEventListener("click", () => {
        html.dataset.style = button.dataset.setStyle;

        styleButtons.forEach(btn => btn.classList.remove("active"));
        button.classList.add("active");
    });
});


// =========================================
// 4. DARK / LIGHT MODE
// =========================================

if (modeToggle) {
    modeToggle.addEventListener("click", () => {

        const currentTheme = html.dataset.theme;
        const newTheme = currentTheme === "dark" ? "light" : "dark";

        html.dataset.theme = newTheme;

        modeToggle.textContent =
            newTheme === "dark" ? "🌙 Dark" : "☀️ Light";
    });
}


// =========================================
// 5. MOBILE SIDEBAR
// =========================================

if (mobileToggle && sidebar) {
    mobileToggle.addEventListener("click", () => {
        sidebar.classList.toggle("open");
    });
}


// =========================================
// 6. TAB SWITCHING
// =========================================

tabButtons.forEach(button => {

    button.addEventListener("click", () => {

        const targetTab = button.dataset.tab;

        tabButtons.forEach(btn => btn.classList.remove("active"));
        panels.forEach(panel => panel.classList.remove("active"));

        button.classList.add("active");

        const targetPanel = document.getElementById(`panel-${targetTab}`);

        if (targetPanel) {
            targetPanel.classList.add("active");
        }

    });

});


// =========================================
// 7. ASK TUTOR CHAT
// =========================================

// Add messages
function addChatMessage(message, sender) {

    welcomeScreen?.remove();

    const wrapper = document.createElement("div");
    wrapper.className = `chat-message ${sender}`;

    const avatar = document.createElement("div");
    avatar.className = "message-avatar";
    avatar.textContent = sender === "user" ? "👤" : "🎓";

    const content = document.createElement("div");
    content.className = "message-content";

    const bubble = document.createElement("div");
    bubble.className = "message-bubble";

    if (sender === "user") {
        bubble.textContent = message;
    } else {
        const rendered = typeof marked !== "undefined"
            ? marked.parse(message)
            : message;

        bubble.innerHTML = typeof DOMPurify !== "undefined"
            ? DOMPurify.sanitize(rendered)
            : document.createTextNode(message).textContent;
    }

    content.appendChild(bubble);

    if (sender === "assistant") {
        addChatCopyButtons(bubble);
    }

    if (sender === "user") {
        wrapper.append(content, avatar);
    } else {
        wrapper.append(avatar, content);
    }

    chatMessages.appendChild(wrapper);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}


// Copy code buttons
function addChatCopyButtons(container) {

    container.querySelectorAll("pre").forEach(pre => {

        if (pre.querySelector(".copy-btn")) return;

        const code = pre.querySelector("code");
        if (!code) return;

        const button = document.createElement("button");
        button.className = "copy-btn";
        button.type = "button";
        button.textContent = "Copy";

        button.addEventListener("click", async () => {
            try {
                await navigator.clipboard.writeText(code.innerText);
                button.textContent = "Copied!";

                setTimeout(() => {
                    button.textContent = "Copy";
                }, 1500);
            } catch {
                button.textContent = "Copy failed";
            }
        });

        pre.appendChild(button);
    });
}


// Typing indicator
function showTypingIndicator() {

    const wrapper = document.createElement("div");
    wrapper.className = "chat-message assistant";
    wrapper.id = "typingIndicator";

    wrapper.innerHTML = `
        <div class="message-avatar">🎓</div>
        <div class="message-content">
            <div class="message-bubble typing-indicator">
                <span></span><span></span><span></span>
            </div>
        </div>
    `;

    chatMessages.appendChild(wrapper);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}


// Send question to Django
askForm?.addEventListener("submit", async event => {

    event.preventDefault();

    const question = questionInput.value.trim();

    if (!question || askBtn.disabled) return;

    const askUrl = askBtn.dataset.askUrl;

    if (!askUrl) {
        console.error("GetExplanation URL missing.");
        return;
    }

    addChatMessage(question, "user");

    questionInput.value = "";
    questionInput.style.height = "auto";
    askBtn.disabled = true;

    showTypingIndicator();

    try {

        const formData = new URLSearchParams();

        formData.append("question", question);

        ["subject", "level", "style", "language", "background"]
            .forEach(id => {
                formData.append(
                    id,
                    document.getElementById(id)?.value || ""
                );
            });

        const csrfToken = askForm.querySelector(
            '[name="csrfmiddlewaretoken"]'
        )?.value;

        const response = await fetch(askUrl, {
            method: "POST",
            headers: {
                "Content-Type": "application/x-www-form-urlencoded",
                "X-CSRFToken": csrfToken || ""
            },
            body: formData.toString()
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "AI Tutor request failed.");
        }

        const answer =
            data.answer ||
            data.explanation ||
            data.response ||
            data.message;

        if (!answer) {
            throw new Error("No answer received from AI Tutor.");
        }

        addChatMessage(answer, "assistant");

    } catch (error) {

        document.getElementById("typingIndicator")?.remove();

        const errorElement = document.createElement("div");
        errorElement.className = "chat-error";
        errorElement.textContent = error.message;

        chatMessages.appendChild(errorElement);

    } finally {

        document.getElementById("typingIndicator")?.remove();

        askBtn.disabled = false;
        questionInput.focus();

    }

});


// Ctrl + Enter to send
questionInput?.addEventListener("keydown", event => {

    if (event.key === "Enter" && event.ctrlKey) {
        event.preventDefault();
        askForm.requestSubmit();
    }

});


// Auto resize input
questionInput?.addEventListener("input", () => {

    questionInput.style.height = "auto";

    questionInput.style.height =
        Math.min(questionInput.scrollHeight, 150) + "px";

});


// Suggested questions
document.querySelectorAll(".suggestion-btn").forEach(button => {

    button.addEventListener("click", () => {

        questionInput.value = button.textContent.trim();
        askForm.requestSubmit();

    });

});


// New chat
newChatBtn?.addEventListener("click", () => {

    chatMessages.innerHTML = "";

    if (welcomeScreen) {
        chatMessages.appendChild(welcomeScreen);
        welcomeScreen.style.display = "block";
    }

    questionInput.value = "";
    questionInput.focus();

});



/* =========================================
   6. AI ANSWER EVALUATION
   ========================================= */

const evaluationForm = document.getElementById('evaluationForm');
const evaluationOutput = document.getElementById('evaluationOutput');
const evaluateBtn = document.getElementById('evaluateBtn');

evaluationForm.addEventListener('submit', async (event) => {
  event.preventDefault();

  const question = document.getElementById('evaluationQuestion').value.trim();
  const topic = document.getElementById('evaluationTopic').value.trim();
  const studentAnswer = document.getElementById('studentAnswer').value.trim();
  const subject = document.getElementById('subject').value;

  if (!question || !topic || !studentAnswer) {
    alert('Please fill in all fields.');
    return;
  }

  const formData = new FormData(evaluationForm);
  formData.set('subject', subject);

  const csrfToken = evaluationForm.querySelector(
    '[name=csrfmiddlewaretoken]'
  ).value;

  evaluationOutput.hidden = false;
  evaluationOutput.textContent = 'Evaluating your answer...';
  evaluateBtn.disabled = true;
  evaluateBtn.textContent = 'Evaluating...';

  try {
    const response = await fetch(evaluationForm.dataset.evaluateUrl, {
      method: 'POST',
      headers: {
        'X-CSRFToken': csrfToken
      },
      body: formData
    });

    const result = await response.json();

    if (!response.ok) {
      throw new Error(result.error || 'Evaluation failed.');
    }

    // Safely display the AI response
    evaluationOutput.innerHTML = '';

    const resultBox = document.createElement('div');

    const heading = document.createElement('h3');
    heading.textContent = result.is_correct
      ? '✅ Correct Answer!'
      : '❌ Needs Improvement';

    resultBox.appendChild(heading);

    const fields = [
      ['Correct Answer', result.correct_answer],
      ['Mistake Type', result.mistake_type || 'None'],
      ['Lesson Learned', result.learning_lesson],
      ['AI Feedback', result.feedback]
    ];

    fields.forEach(([label, value]) => {
      const paragraph = document.createElement('p');
      const strong = document.createElement('strong');

      strong.textContent = label + ': ';
      paragraph.appendChild(strong);
      paragraph.appendChild(
        document.createTextNode(value || 'Not available')
      );

      resultBox.appendChild(paragraph);
    });

    evaluationOutput.appendChild(resultBox);

  } catch (error) {
    evaluationOutput.textContent = error.message;
    console.error('Evaluation error:', error);

  } finally {
    evaluateBtn.disabled = false;
    evaluateBtn.textContent = 'Evaluate My Answer';
  }
});