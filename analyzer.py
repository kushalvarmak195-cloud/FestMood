"""
analyzer.py
Core sentiment analysis engine for FestMood.
Uses VADER (Valence Aware Dictionary and sEntiment Reasoner) — optimized for
short, informal text like social-media posts and feedback forms.
"""

import csv
import os
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

# ── Category keyword map ─────────────────────────────────────────────────────
CATEGORY_KEYWORDS = {
    "Food & Catering": [
        "food", "stall", "snack", "eat", "drink", "canteen", "menu",
        "taste", "hungry", "beverage", "meal", "refreshment", "water",
        "lunch", "dinner", "breakfast", "cafe", "coffee", "tea",
    ],
    "Speakers & Talks": [
        "speaker", "talk", "session", "presentation", "keynote", "lecture",
        "panel", "host", "speech", "topic", "content", "knowledge", "expert",
        "seminar", "workshop", "q&a", "discussion",
    ],
    "Performances": [
        "music", "dance", "band", "artist", "concert", "performance", "stage",
        "show", "sing", "dj", "act", "cultural", "drama", "skit", "comedy",
        "entertainment", "performer",
    ],
    "Venue & Logistics": [
        "venue", "place", "location", "parking", "crowd", "seating", "hall",
        "space", "entry", "exit", "transport", "ac", "air", "temperature",
        "infrastructure", "screen", "audio", "sound", "mic",
    ],
    "Organization": [
        "organized", "schedule", "timing", "management", "team", "staff",
        "volunteer", "plan", "coordination", "registration", "registration",
        "queue", "delay", "on time", "punctual", "arrangement", "committee",
    ],
}

SENTIMENT_THRESHOLDS = {
    "positive": 0.05,
    "negative": -0.05,
}

EMOJI_MAP = {
    "POSITIVE": "Positive",
    "NEGATIVE": "Negative",
    "NEUTRAL":  "Neutral",
}


class FeedbackAnalyzer:
    """Wraps VADER and adds category detection."""

    def __init__(self):
        self._vader = SentimentIntensityAnalyzer()

    # ── Public API ────────────────────────────────────────────────────────────

    def analyze(self, text: str) -> dict:
        """Analyze a single feedback string. Returns a rich result dict."""
        scores    = self._vader.polarity_scores(text)
        compound  = scores["compound"]
        sentiment = self._classify(compound)
        category  = self._detect_category(text)

        return {
            "text":      text,
            "compound":  compound,
            "pos":       scores["pos"],
            "neu":       scores["neu"],
            "neg":       scores["neg"],
            "sentiment": sentiment,
            "category":  category,
            "emoji":     EMOJI_MAP[sentiment],
        }

    def analyze_csv(self, filepath: str) -> list[dict]:
        """
        Read feedback from a CSV and return a list of result dicts.
        Looks for a column named 'feedback' (case-insensitive).
        Falls back to the first column if no 'feedback' column is found.
        """
        results = []
        try:
            with open(filepath, newline="", encoding="utf-8-sig") as f:
                reader = csv.DictReader(f)
                # Find the feedback column
                fieldnames = [fn.strip().lower() for fn in (reader.fieldnames or [])]
                if "feedback" in fieldnames:
                    col = reader.fieldnames[fieldnames.index("feedback")]
                elif fieldnames:
                    col = reader.fieldnames[0]
                else:
                    return []

                for row in reader:
                    text = (row.get(col) or "").strip()
                    if text:
                        results.append(self.analyze(text))
        except Exception as e:
            print(f"Error reading CSV: {e}")
        return results

    def summary_stats(self, results: list[dict]) -> dict:
        """Compute aggregate statistics from a list of result dicts."""
        if not results:
            return {}
        total    = len(results)
        counts   = {"POSITIVE": 0, "NEGATIVE": 0, "NEUTRAL": 0}
        cat_pos  = {}  # positive counts per category
        cat_tot  = {}  # total counts per category

        for r in results:
            counts[r["sentiment"]] += 1
            cat = r["category"]
            cat_tot[cat]  = cat_tot.get(cat, 0)  + 1
            if r["sentiment"] == "POSITIVE":
                cat_pos[cat] = cat_pos.get(cat, 0) + 1

        avg_compound = sum(r["compound"] for r in results) / total

        # Determine overall mood label
        pos_pct = counts["POSITIVE"] / total * 100
        if pos_pct >= 60:
            mood = "GREAT VIBES 🎉"
        elif pos_pct >= 40:
            mood = "MIXED FEELINGS 🤔"
        else:
            mood = "NEEDS IMPROVEMENT ⚠️"

        # Category satisfaction (% positive per category)
        cat_satisfaction = {}
        for cat, tot in cat_tot.items():
            cat_satisfaction[cat] = {
                "total":   tot,
                "positive": cat_pos.get(cat, 0),
                "pct":     round(cat_pos.get(cat, 0) / tot * 100, 1),
            }

        return {
            "total":            total,
            "counts":           counts,
            "pos_pct":          round(pos_pct, 1),
            "neg_pct":          round(counts["NEGATIVE"] / total * 100, 1),
            "neu_pct":          round(counts["NEUTRAL"]  / total * 100, 1),
            "avg_compound":     round(avg_compound, 4),
            "overall_mood":     mood,
            "cat_satisfaction": cat_satisfaction,
        }

    # ── Private helpers ───────────────────────────────────────────────────────

    def _classify(self, compound: float) -> str:
        if compound >= SENTIMENT_THRESHOLDS["positive"]:
            return "POSITIVE"
        if compound <= SENTIMENT_THRESHOLDS["negative"]:
            return "NEGATIVE"
        return "NEUTRAL"

    def _detect_category(self, text: str) -> str:
        text_lower = text.lower()
        best_cat   = "General / Overall"
        best_hits  = 0
        for cat, keywords in CATEGORY_KEYWORDS.items():
            hits = sum(1 for kw in keywords if kw in text_lower)
            if hits > best_hits:
                best_hits = hits
                best_cat  = cat
        return best_cat
