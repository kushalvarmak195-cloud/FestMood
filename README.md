#  FestMood — College Fest Feedback Sentiment Analyzer

> A CLI tool that instantly gauges attendee mood from event feedback using AI-powered Sentiment Analysis.

---

##  Problem Statement

After a university hackathon or cultural fest, student organizers collect hundreds of free-text feedback responses. Reading through each one manually to gauge the event's success is exhausting and time-consuming. **FestMood** solves this by automatically classifying each response as Positive, Negative, or Neutral — and generating an instant mood report, broken down by category (Food, Venue, Speakers, Performances, etc.).

---

##  AI Technique Used

This project uses **VADER (Valence Aware Dictionary and sEntiment Reasoner)** — a lexicon and rule-based sentiment analysis model developed for short, informal text. It is specifically effective for:
- Social media posts
- Short feedback forms
- Colloquial language with slang and punctuation cues

VADER assigns a **compound score** from −1.0 (most negative) to +1.0 (most positive):

| Score Range     | Sentiment |
|-----------------|-----------|
| ≥ +0.05         | POSITIVE  |
| ≤ −0.05         | NEGATIVE  |
| Between both    | NEUTRAL   |

---

##  Project Structure

```
FestMood/
├── main.py               # CLI entry point & menu
├── analyzer.py           # VADER sentiment engine + category detection
├── report.py             # Report & CSV export generator
├── requirements.txt      # Python dependencies
├── sample_feedback.csv   # 40 realistic fest feedback rows
└── outputs/              # Generated reports saved here (auto-created)
```

---

##  Setup & Installation

### Prerequisites
- Python 3.10 or higher

### 1. Clone the repository
```bash
git clone https://github.com/kushalvarmak195-cloud/FestMood.git
cd FestMood
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Run the app
```bash
python main.py
```

---

##  Features & How to Use

When you run `python main.py`, you'll see the main menu:

```
Main Menu
┌──────────────────────────────────────────────────────┐
│  1  Analyze a single feedback comment                │
│  2  Analyze feedback from a CSV file (bulk mode)     │
│  0  Exit                                             │
└──────────────────────────────────────────────────────┘
```

### Option 1 — Single Comment
Type any feedback and instantly see its sentiment, score, and detected category:
```
Enter feedback: The music was absolutely incredible!
┌─────────────────────────────────────────────┐
│    POSITIVE                               │
│  Compound Score:  +0.6970                  │
│  Category:        Performances             │
└─────────────────────────────────────────────┘
```

### Option 2 — Bulk CSV Analysis
Point the tool at a CSV file with a `feedback` column. It processes all rows and displays:
- An overall mood summary (Great Vibes / Mixed Feelings / Needs Improvement)
- A table of individual results
- Option to export the results as a new CSV


---

##  CSV Format

Your input CSV must have a column called `feedback` (case-insensitive). Example:

```csv
feedback
"The DJ was absolutely amazing, best night ever!"
"Food stalls ran out of snacks too early."
"Workshop was informative and well organized."
```

A ready-to-use sample is provided at `sample_feedback.csv`.

---

##  Feedback Categories

FestMood automatically detects which aspect of the fest each comment is about:

| Category          | Trigger Keywords (examples)                        |
|-------------------|----------------------------------------------------|
|  Food & Catering  | food, stall, snack, drink, taste, canteen          |
|  Speakers & Talks | speaker, session, keynote, talk, workshop          |
|  Performances     | music, dance, band, stage, concert, dj             |
|  Venue & Logistics| venue, parking, crowd, seating, sound, audio       |
|  Organization     | schedule, timing, volunteer, management, queue     |
|  General / Overall| (default when no specific category is matched)     |

---

##  Dependencies

| Library          | Purpose                          | Version  |
|------------------|----------------------------------|----------|
| `vaderSentiment` | Core sentiment analysis model    | ≥ 3.3.2  |
| `rich`           | Beautiful terminal output        | ≥ 13.0.0 |

---

##  Future Enhancements

- Export reports as PDF
- Real time analysis of Google Forms responses via API
- Multilingual support (Hindi, Tamil, etc.)
- Aspect based sentiment (ABSA) for more fine-grained insights
- Web dashboard for event organizers

---

##  Author

**K Kushal varma**  
Reg No: 25BCE10447  
Course: Fundamentals of AI and ML — CSA2001

---

##  License

This project is submitted as an academic project for CSA2001. All code is original.
