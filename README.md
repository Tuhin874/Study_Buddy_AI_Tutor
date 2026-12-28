# Study Buddy AI Tutor 🤖📚

### An AI-powered learning assistant that helps students learn, understand mistakes, and improve through personalized teaching.

## 🚀 About the Project

Study Buddy AI Tutor is an intelligent educational assistant built to make learning more interactive and personalized.

Unlike a traditional chatbot, Study Buddy is designed around an experience-based learning approach. It evaluates student answers, identifies mistakes, stores learning experiences, and uses relevant learning context to support future teaching.

The goal is to build an AI tutor that doesn't just provide answers but helps students understand **why they made mistakes and how to improve.**

## 🏆 Hackathon Problem Statement

**Hackathon:** LearningPanda National AI Agent Hackathon 2026

**Selected Track:** Track 2 – Agent Memory, Continual Learning and Orchestration

**Selected Problem Statement:** PS07 – AI Agents That Learn From Experience and Mistakes

**Our Approach:**

Study Buddy AI Tutor addresses the challenge of AI agents repeating mistakes by implementing an experience-based learning architecture.

The system evaluates student responses, identifies mistakes, records learning experiences, retrieves relevant previous experiences and uses that context to improve future tutoring interactions.

Rather than relying only on the current conversation, the system aims to make previous learning experiences useful for subsequent interactions.

**Core Innovation:** Transforming student mistakes into reusable learning experiences that help an AI tutor deliver more adaptive and personalized teaching.


## 🎯 Problem Statement

Students often struggle with:
- Understanding difficult concepts.
- Identifying why their answers are incorrect.
- Getting personalized explanations.
- Remembering and correcting repeated mistakes.
- Finding learning resources suited to their learning level.

Traditional learning systems often provide the same explanations to every student.

Study Buddy aims to address these challenges through AI-powered evaluation, memory, and adaptive teaching.

## ✨ Key Features

### 1. AI Tutor
- Ask questions on different subjects and topics.
- Receive AI-generated explanations.
- Get personalized teaching based on learning preferences.
- Supports multiple language and learning-style preferences.

### 2. AI Quiz Generator
- Generate quizzes on selected topics.
- Choose the number of questions.
- Receive automatically generated multiple-choice questions.
- Submit answers and receive evaluation.

### 3. AI Answer Evaluation
- Evaluates students' written answers.
- Identifies incorrect or incomplete understanding.
- Generates the correct answer.
- Identifies the type of mistake.
- Provides explanations and learning lessons.

### 4. Experience-Based Learning
The Experience Agent is designed to record student learning experiences, including:
- Questions and student answers.
- Correct and incorrect results.
- Mistake types.
- Correct answers and lessons learned.

### 5. Student Memory
The Memory Agent retrieves relevant previous learning experiences to help the tutor understand a student's learning history.

### 6. Adaptive Teaching
The Tutor Agent uses available learning context and student preferences to provide more relevant explanations and teaching strategies.

## 🧠 AI Agent Architecture

The project is organized around multiple cooperating AI components.

| Component | Responsibility |
|---|---|
| Tutor Agent | Answers questions and generates explanations |
| Evaluation Agent | Evaluates student answers and identifies mistakes |
| Experience Agent | Records learning experiences |
| Memory Agent | Retrieves relevant student learning history |

### Learning Cycle

1. Student asks a question or submits an answer.
2. Evaluation Agent evaluates the response.
3. Experience Agent records the learning experience.
4. Memory Agent stores and retrieves relevant experiences.
5. Tutor Agent uses available context to personalize future teaching.
6. The system can update its understanding as new learning experiences are recorded.

## 🛠️ Technology Stack

- **Backend:** Python, Django
- **AI Model:** Google Gemini API
- **Frontend:** HTML, CSS, JavaScript
- **Database:** SQLite (development)
- **Environment Configuration:** Python dotenv
- **Version Control:** Git and GitHub

## 📂 Project Structure

```text
Study_Buddy_AI_Tutor/
│
├── Base/
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
│
├── Learning/
│   ├── Agents/
│   │   ├── __init__.py
│   │   ├── tutor_agent.py
│   │   ├── memory_agent.py
│   │   ├── evaluation.py
│   │   └── experience_agent.py
│   │
│   ├── migrations/
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── models.py
│   ├── tests.py
│   ├── urls.py
│   └── views.py
│
├── Static/
│   └── Learning/
│       ├── Design.css
│       ├── Design.js
│       ├── Evaluation.js
│       ├── Quiz.js
│       └── Script.js
│
├── Templates/
│   ├── Layout/
│   │   ├── Footer.html
│   │   ├── Header.html
│   │   └── Layout.html
│   │
│   ├── Learning/
│   │   ├── Adaptivelearning.html
│   │   ├── Dashboard.html
│   │   ├── Evaluation.html
│   │   ├── Experiencememory.html
│   │   ├── Home.html
│   │   └── Quiz.html
│   │
│   └── Partials/
│       ├── Evaluationcontent.html
│       ├── Homeprefe.html
│       ├── Hometabs.html
│       ├── Hometutorchat.html
│       └── Quizcontent.html
│
├── manage.py
├── requirements.txt
├── .gitignore
└── README.md
```

## ⚙️ Installation and Setup

### Prerequisites

- Python installed
- Git installed
- Google Gemini API key

### 1. Clone the repository

```bash
git clone https://github.com/Tuhin874/Study_Buddy_AI_Tutor.git
```

### 2. Navigate to the project

```bash
cd Study_Buddy_AI_Tutor
```

### 3. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure environment variables

Create a `.env` file in the project root:

```env
GEMINI_CLIENT_API_KEY=your_gemini_api_key
SECRET_KEY=your_django_secret_key
DEBUG=True
ASSISTANT_NAME=Study Buddy
```

**Important:** Never upload your real API key or Django secret key to GitHub.

### 6. Apply database migrations

```bash
python manage.py migrate
```

### 7. Start the development server

```bash
python manage.py runserver
```

Open the application:

```text
http://127.0.0.1:8000/
```

## 🌐 Live Demo

🚀 **Try Study Buddy AI Tutor here:**

[https://study-buddy-ai-tutor-j3dv.onrender.com](https://study-buddy-ai-tutor-j3dv.onrender.com)

**GitHub Repository:** https://github.com/Tuhin874/Study_Buddy_AI_Tutor

## 🔐 Security

- API credentials are stored in environment variables.
- Django CSRF protection is used for POST requests.
- Secret configuration files should not be committed to the repository.

## 🔮 Future Improvements

- More advanced long-term student memory.
- Better detection of repeated conceptual mistakes.
- Learning progress analytics.
- Stronger personalized learning strategies.
- Testing whether learned strategies transfer to unfamiliar questions.
- More comprehensive evaluation of agent performance.

## 🤖 AI Tools and Development Disclosure

- Google Gemini API is used for AI-powered tutoring and educational evaluation.
- ChatGPT (OpenAI) was used as an AI-assisted development and debugging tool.
- The project uses Python, Django, JavaScript, HTML and CSS for implementation.

## 👨‍💻 Project Information

**Project Name:** Study Buddy AI Tutor

**Category:** AI Agents / Education Technology

**Hackathon:** LearningPanda National AI Agent Hackathon 2026

**Project Focus:** Experience-based learning, mistake identification, student memory and adaptive teaching.

---

*Helping students learn from mistakes, one question at a time.* 📚