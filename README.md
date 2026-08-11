# 🎯 DreamCraft AI

**AI-Powered Goal Achievement Assistant** — A console-based Python application that acts as your personal AI coach, teacher, planner, examiner, and progress advisor.

---

## ✨ Features

| Feature | Description |
|--------|-------------|
| 🎯 **Goal Creation** | Create goals with AI refinement and validation |
| 🗺️ **AI Roadmap** | Structured phase-by-phase learning roadmap |
| 📚 **Daily Tasks** | 3-5 AI-generated tasks with rich lesson content |
| ✅ **Task Completion** | Track progress with streak counting |
| 🧪 **Weekly Tests** | MCQ, True/False, Fill-in-blank, Short Answer |
| 📊 **Progress Dashboard** | Stats, charts, weak/mastered topics |
| 🤖 **AI Duration Advisor** | Recommends adjusting your timeline based on pace |

---

## 🛠️ Technology Stack

- **Python 3.11+**
- **Rich** — Beautiful terminal UI
- **Typer** — CLI framework
- **SQLAlchemy 2.0** — ORM with SQLite
- **Pydantic 2.0** — Data validation
- **Google Gemini API** — AI features (`gemini-1.5-flash`)
- **python-dotenv** — Environment variables
- **pytest** — Testing

---

## 🚀 Setup

### 1. Clone the project

```bash
git clone <repository-url>
cd "DreamCraft AI"
```

### 2. Create a virtual environment

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Get a Free Gemini API Key

1. Go to [Google AI Studio](https://aistudio.google.com/app/apikey)
2. Sign in with your Google account
3. Click **"Create API Key"**
4. Copy the generated key

> ✅ The **Gemini 1.5 Flash** model used by DreamCraft AI is **completely free** for personal use.

### 5. Configure Environment Variables

```bash
# Copy the example file
copy .env.example .env   # Windows
cp .env.example .env     # macOS/Linux
```

Edit `.env`:

```env
GEMINI_API_KEY=your_actual_api_key_here
GEMINI_MODEL=gemini-1.5-flash
DATABASE_URL=sqlite:///dreamcraft.db
```

---

## ▶️ Running the App

### Interactive Menu (recommended)

```bash
python run.py
```

### Direct CLI Commands

```bash
python run.py create-goal      # Create a new goal
python run.py goals            # List all your goals
python run.py today            # View/generate today's tasks
python run.py complete-task    # Mark a task as done
python run.py generate-test    # Generate weekly test
python run.py submit-test      # Answer and grade your test
python run.py progress         # View progress dashboard
python run.py advisor          # Get AI duration advice
python run.py --help           # Show all commands
```

---

## 🗺️ Sample Workflow

1. **First Run** — Enter your name and email (one-time setup)
2. **Create a Goal** — e.g., "Learn Python in 3 months"
   - AI refines your goal and adds coaching notes
   - AI generates a phased roadmap
3. **Every Day** — View and work through today's 3-5 tasks
   - Each task has a full lesson with explanation, analogies, exercises
4. **Complete Tasks** — Mark them done, watch your streak grow 🔥
5. **Weekly Test** — Take a test on what you learned this week
6. **Progress Check** — See your dashboard with stats and insights
7. **AI Advisor** — Every 2 weeks, get AI advice on adjusting your timeline

---

## 📁 Project Structure

```
DreamCraft AI/
├── app/
│   ├── config.py          # Settings and environment
│   ├── database.py        # SQLAlchemy engine + sessions
│   ├── cli.py             # Typer CLI + interactive menu
│   ├── main.py            # App entry point
│   ├── models/            # SQLAlchemy database models
│   ├── schemas/           # Pydantic validation schemas
│   ├── services/          # Business logic + AI calls
│   │   ├── ai_service.py  # All Gemini API integration
│   │   ├── goal_service.py
│   │   ├── roadmap_service.py
│   │   ├── task_service.py
│   │   ├── test_service.py
│   │   ├── progress_service.py
│   │   └── advisor_service.py
│   └── utils/             # Helpers (display, date, JSON)
├── tests/                 # pytest test suite
├── .env.example           # Environment variable template
├── requirements.txt
├── run.py                 # 🚀 Start here
└── README.md
```

---

## 🤖 AI Features Explained

### Goal Refinement
When you submit a goal, Gemini analyzes it for clarity, realism, and specificity — then returns a refined version with coaching notes.

### Roadmap Generation
Gemini creates a full phase-by-phase learning plan with weekly topics and milestones, tailored to your skill level and available time.

### Daily Task Generation
Each day's tasks include:
- Full lesson with core explanation
- Real-world analogy
- Step-by-step breakdown
- Common mistakes to avoid
- Hands-on practice exercise
- Key takeaways and quick check questions

### Weekly Testing
Tests cover all learned material with mixed question types. Short-answer questions are graded by AI with detailed feedback.

### Duration Advisor
After analyzing your completion rate, test scores, streaks, and missed days, the AI recommends whether to:
- ⚡ **Reduce** your timeline (you're ahead!)
- ✅ **Keep same** (on track)
- 📈 **Increase** duration (need more time)
- ⏸ **Pause and recalibrate** (engagement is low)

---

## 🧪 Running Tests

```bash
pytest tests/ -v
```

> Tests use an in-memory SQLite database and mocked AI responses — **no API key needed**.

---

## 🔮 Roadmap (Future)

- [ ] **Claude AI** provider as alternative to Gemini
- [ ] **FastAPI backend** for REST API access
- [ ] **React frontend** dashboard
- [ ] **Multi-user support** with authentication
- [ ] **Export progress** to PDF/CSV
- [ ] **Spaced repetition** for review scheduling

---

## 📝 License

MIT License — Free to use and modify.
