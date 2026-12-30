# ✦ BriefReady
### Turn Vague Client Requests into Clear Project Plans

**BriefReady** is an AI-powered project intelligence platform that transforms unclear client requests into structured, actionable project briefs.

It helps freelancers, developers, and small teams understand client expectations, identify missing information, and reduce misunderstandings before starting a project.

---

## 🚀 The Problem

Client requests often arrive through informal messages and emails. These requests may contain vague descriptions, incomplete requirements, unclear deadlines, and missing budget information.

This can lead to misunderstandings, unnecessary revisions, and project delays.

## 💡 Our Solution

BriefReady analyses the original client request using AI and rule-based validation to create a structured project brief.

It identifies what is clearly stated, what needs clarification, and what information is missing.

## ✨ Key Features

- **AI-Powered Request Analysis:** Analyse natural-language client requests.
- **Requirement Classification:** Categorise requirements as Confirmed, Unclear, or Missing.
- **Source Quote Verification:** Display original client wording alongside extracted requirements.
- **Missing Information Detection:** Identify missing project details such as deadlines and budgets.
- **Deliverables Checklist:** Generate a structured list of project deliverables.
- **Client Questions:** Suggest relevant questions to clarify uncertainties.
- **Editable Project Brief:** Review and edit the generated brief.
- **Copy Brief:** Copy the generated project brief for further use.
- **Caching:** Reuse previously generated analysis for repeated requests.

## 🛠️ Technology Stack

| Component | Technology |
|---|---|
| Frontend | Angular |
| Styling | SCSS |
| Backend | Python, FastAPI |
| AI Integration | Google Gemini API |
| Data Validation | Rule-based checks |
| Development Environment | Visual Studio Code |

## ⚙️ System Architecture

1. User enters an original client request.
2. Angular frontend sends the request to the FastAPI backend.
3. Backend analyses the request using Gemini and rule-based checks.
4. Extracted requirements are validated against the original wording.
5. Requirements are classified into Confirmed, Unclear, and Missing.
6. The application generates deliverables, client questions, and an editable project brief.
7. Results are displayed in the dashboard.

## 📂 Project Structure

```text
BriefReady/
│
├── frontend/
│   ├── src/
│   │   └── app/
│   ├── public/
│   ├── package.json
│   ├── package-lock.json
│   ├── angular.json
│   └── .gitignore
│
├── backend/
│   ├── main.py
│   ├── requirements.txt
│   └── .gitignore
│
└── README.md
```

## 💻 Local Setup and Installation

### Prerequisites

- Python 3.10 or later
- Node.js and npm
- Google Gemini API key
- Visual Studio Code

### 1. Clone the repository

```bash
git clone https://github.com/AbishekTech06/BriefReady.git
cd BriefReady
```

### 2. Backend Setup

```bash
cd backend
py -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Create a `.env` file inside the backend folder:

```env
GEMINI_API_KEY=your_gemini_api_key
```

Start the backend:

```bash
py -m uvicorn main:app --reload
```

Backend API documentation:

`http://127.0.0.1:8000/docs`

### 3. Frontend Setup

Open another terminal:

```bash
cd frontend
npm install
npm start
```

Open the application:

`http://localhost:4200/`

## 🔐 Security

- Gemini API credentials are stored in backend environment variables.
- API keys must never be committed to the public repository.
- Environment files and virtual environments are excluded using `.gitignore`.

## 👥 Team innovators

**Hackathon Project: BriefReady**

- **Abishek K** – Backend Development, AI Integration and Testing.
- **Paruvathanachiar P** – Frontend Development, UI Design and Documentation.

## 🔮 Future Enhancements

1. Smart Requirement Prioritisation.
2. Project Brief Version History.
3. Downloadable Professional PDF Reports.

## 🎯 Project Goal

To make client communication clearer, project requirements more reliable, and project planning more efficient through AI-powered analysis.

---

**Built with passion by Team innovators.** ✦
