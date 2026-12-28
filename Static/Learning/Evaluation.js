/* =========================================
   1. AI ANSWER EVALUATION
   ========================================= */
console.log("Evaluation.js is running!");
function decodeHtmlEntities(text) {
    const textarea = document.createElement('textarea');
    let decoded = text;

    for (let i = 0; i < 5; i++) {
        textarea.innerHTML = decoded;

        if (textarea.value === decoded) {
            break;
        }

        decoded = textarea.value;
    }

    return decoded;
}

const evaluationForm = document.getElementById('evaluationForm');

if (evaluationForm) {
  const evaluationOutput = document.getElementById('evaluationResult');
  const evaluateBtn = evaluationForm.querySelector('button[type="submit"]');

  evaluationForm.addEventListener('submit', async (event) => {
    event.preventDefault();

    const question = document.getElementById('evalQuestion').value.trim();
    const topic = document.getElementById('evalTopic').value.trim();
    const studentAnswer = document.getElementById('evalAnswer').value.trim();
    const subject = document.getElementById('evalSubject').value;

    if (!question || !topic || !studentAnswer) {
      alert('Please fill in all fields.');
      return;
    }

    const formData = new FormData(evaluationForm);
    formData.set('subject', subject);
    formData.set('topic', topic);
    formData.set('question', question);
    formData.set('student_answer', studentAnswer);


    const csrfToken = evaluationForm.querySelector(
      '[name="csrfmiddlewaretoken"]'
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
      console.log("RAW EVALUATION RESULT:", result);

      if (!response.ok) {
        throw new Error(result.error || 'Evaluation failed.');
      }

      // Safely display the AI response
      evaluationOutput.innerHTML = '';

      const resultBox = document.createElement('div');
      resultBox.className = 'evaluation-result-card'; // Added class for spacing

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
          document.createTextNode(
                value ? decodeHtmlEntities(value) : 'Not available'
          )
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
}
