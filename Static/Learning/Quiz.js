// =====================================
// STUDY BUDDY - QUIZ GENERATOR
// =====================================

document.addEventListener("DOMContentLoaded", function () {

    const quizBtn = document.getElementById("quizBtn");
    const quizTopic = document.getElementById("quizTopic");
    const quizCount = document.getElementById("quizCount");
    const quizOutput = document.getElementById("quizOutput");

    const quizContainer = document.getElementById("quizContainer");


    const learningStyle = document.getElementById("style");
    const Preflanguage = document.getElementById("language");
    const Learninglevel = document.getElementById("level");
    


    if (!quizBtn || !quizContainer) return;

    quizBtn.addEventListener("click", async function () {

        const topic = quizTopic.value.trim();
        const Lstyle = learningStyle?.value || "Conceptual";
        const Planguage = Preflanguage?.value || "English";
        const Llevel = Learninglevel?.value || "Beginner";
        const count = quizCount.value;
        const url = quizContainer.dataset.generateUrl;

        if (!topic) {
            quizOutput.innerHTML =
                "<p class='error-message'>Please enter a quiz topic.</p>";
            return;
        }

        const csrfToken = document.querySelector(
            '[name=csrfmiddlewaretoken]'
        )?.value;
        
        if (!csrfToken) {
            console.error("CSRF token not found.");
        }

        if (!csrfToken) {
            quizOutput.innerHTML =
                "<p class='error-message'>CSRF token not found.</p>";
            return;
        }

        const formData = new FormData();
        formData.append("topic", topic);
        formData.append("count", count);
        formData.append("Lstyle", Lstyle)
        formData.append("Planguage", Planguage)
        formData.append("Llevel", Llevel)

        quizBtn.disabled = true;
        quizBtn.textContent = "Generating...";
        quizOutput.innerHTML = "<p>🤖 Your AI Tutor is preparing your quiz. Please wait...</p>";

        try {
            const response = await fetch(url, {
                method: "POST",
                headers: {
                    "X-CSRFToken": csrfToken
                },
                body: formData
            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.error || "Something went wrong.");
            }

            displayQuiz(data.questions);

        } catch (error) {
            quizOutput.innerHTML =
                `<p class="error-message">${error.message}</p>`;
        } finally {
            quizBtn.disabled = false;
            quizBtn.textContent = "Generate Quiz";
        }

    });

});




// DISPLAY GENERATED QUIZ

function displayQuiz(questions) {

    const quizOutput = document.getElementById("quizOutput");
    const quizContainer = document.getElementById("quizContainer");
    const submitUrl = quizContainer.dataset.submitUrl;
    const quizTopic = document.getElementById("quizTopic");

    quizOutput.innerHTML = "";

    const form = document.createElement("form");
    form.id = "generatedQuizForm";

    questions.forEach((question, index) => {

        const card = document.createElement("div");
        card.className = "card quiz-question";

        const heading = document.createElement("h4");
        heading.textContent = `${index + 1}. ${question.question}`;

        card.appendChild(heading);

        question.options.forEach((option) => {

            const label = document.createElement("label");

            const radio = document.createElement("input");
            radio.type = "radio";
            radio.name = `question_${index}`;
            radio.value = option;
            radio.required = true;

            label.appendChild(radio);
            label.appendChild(
                document.createTextNode(" " + option)
            );

            card.appendChild(label);
            card.appendChild(document.createElement("br"));
        });

        form.appendChild(card);
    });

    const submitBtn = document.createElement("button");
    submitBtn.type = "submit";
    submitBtn.className = "btn btn-primary";
    submitBtn.textContent = "Submit Quiz";

    form.appendChild(submitBtn);
    quizOutput.appendChild(form);


    // CHECK ANSWERS AND CALCULATE SCORE
    
        form.addEventListener("submit", function (event) {
    
            event.preventDefault();
    
            let score = 0;

            const submittedAnswers = [];
            
            questions.forEach((question, index) => {
            
                const selected = form.querySelector(
                    `input[name="question_${index}"]:checked`
                );
            
                submittedAnswers.push(
                    selected ? selected.value : null
                );
            
            });


    
            questions.forEach((question, index) => {
    
                const selected = form.querySelector(
                    `input[name="question_${index}"]:checked`
                );
    
                if (selected && selected.value === question.answer) {
                    score++;
                }
            });
    
            const percentage = Math.round(
                (score / questions.length) * 100
            );
            

            const csrfToken = document.querySelector(
                '[name=csrfmiddlewaretoken]'
            ).value;
            
            fetch(submitUrl, {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                    "X-CSRFToken": csrfToken
                },
                body: JSON.stringify({
                    topic: quizTopic.value.trim(),
                    questions: questions,
                    submitted_answers: submittedAnswers,
                    score: score
                })
            })
            .then(response => response.json())
            .then(data => {
                console.log("Quiz History:", data.message || data.error);
            })
            .catch(error => {
                console.error("Quiz History Error:", error);
            });            
            
            const result = document.createElement("div");
            result.className = "card quiz-result";
    
            const heading = document.createElement("h3");
            heading.textContent = "Quiz Result 🎉";
    
            const scoreText = document.createElement("h2");
            scoreText.textContent =
                `${score} / ${questions.length}`;
    
            const percentageText = document.createElement("p");
            percentageText.textContent =
                `Your Score: ${percentage}%`;
    
            result.appendChild(heading);
            result.appendChild(scoreText);
            result.appendChild(percentageText);
    

            questions.forEach((question, index) => {
            
                const selected = form.querySelector(
                    `input[name="question_${index}"]:checked`
                );
            
                const review = document.createElement("div");
                review.className = "quiz-answer-review";
            
                const status = document.createElement("h4");
            
                if (selected && selected.value === question.answer) {
                    status.textContent = `Question ${index + 1}: Correct ✓`;
                    status.className = "correct-answer";
                } else {
                    status.textContent = `Question ${index + 1}: Incorrect ✗`;
                    status.className = "incorrect-answer";
                }
            
                const correctText = document.createElement("p");
                correctText.textContent = `Correct Answer: ${question.answer}`;
            
                const explanation = document.createElement("p");
                explanation.textContent = question.explanation;
            
                review.appendChild(status);
                review.appendChild(correctText);
                review.appendChild(explanation);
            
                result.appendChild(review);
            });

    
            quizOutput.appendChild(result);

            // RETAKE QUIZ BUTTON
            const retakeBtn = document.createElement("button");
            retakeBtn.type = "button";
            retakeBtn.className = "btn btn-primary";
            retakeBtn.textContent = "🔄 Retake Quiz";
            
            retakeBtn.addEventListener("click", function () {
                document.getElementById("quizBtn").click();
            });
            
            result.appendChild(retakeBtn);
    
            submitBtn.disabled = true;
            submitBtn.textContent = "Quiz Submitted";
    
        });
    }
