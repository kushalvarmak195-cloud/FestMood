"""
FestMood - College Fest Feedback Sentiment Analyzer
"""

import sys
import os
from analyzer import FeedbackAnalyzer
from report import ReportGenerator

from rich.console import Console

console = Console()

def print_menu():
    console.print("\n[bold cyan]Main Menu[/bold cyan]")
    console.print("[bold yellow]1[/bold yellow]  Analyze a single feedback comment")
    console.print("[bold yellow]2[/bold yellow]  Analyze feedback from a CSV file (bulk mode)")
    console.print("[bold yellow]0[/bold yellow]  Exit")

def single_analysis_mode(analyzer):
    """Interactively analyze one feedback comment at a time."""
    console.print("\n[bold cyan]── Single Comment Analysis ──[/bold cyan]")
    console.print("[dim]Type 'back' to return to the main menu.[/dim]\n")

    while True:
        try:
            text = console.input("[bold yellow]Enter feedback:[/bold yellow] ").strip()
        except (KeyboardInterrupt, EOFError):
            break

        if text.lower() == "back":
            break
        if not text:
            console.print("[dim]Please enter some text.[/dim]")
            continue

        result = analyzer.analyze(text)
        _display_single_result(result)

def _display_single_result(result):
    sentiment   = result["sentiment"]
    score       = result["compound"]
    category    = result["category"]
    emoji       = result["emoji"]
    color_map   = {"POSITIVE": "green", "NEGATIVE": "red", "NEUTRAL": "yellow"}
    color       = color_map[sentiment]

    console.print(f"\n[bold {color}]{sentiment}[/bold {color}]")
    console.print(f"[white]Compound Score:[/white]  [bold]{score:+.4f}[/bold]")
    console.print(f"[white]Category:[/white]        [bold cyan]{category}[/bold cyan]")
    console.print(f"[dim]Pos: {result['pos']:.2f}  |  Neu: {result['neu']:.2f}  |  Neg: {result['neg']:.2f}[/dim]\n")

def bulk_analysis_mode(analyzer, report_gen):
    """Analyze all feedback from a CSV file."""
    console.print("\n[bold cyan]── Bulk CSV Analysis ──[/bold cyan]")
    console.print("[dim]CSV must have a column called 'feedback' (or just one column of text).[/dim]\n")

    default = os.path.join(os.path.dirname(__file__), "data", "sample_feedback.csv")
    path = console.input(
        f"[bold yellow]Enter CSV path[/bold yellow] [dim](type sample_feedback.csv for sample)[/dim]: "
    ).strip()
    if not path:
        path = default

    if not os.path.exists(path):
        console.print(f"[red]File not found:[/red] {path}")
        return

    results = analyzer.analyze_csv(path)
    if not results:
        console.print("[red]No feedback rows found in the file.[/red]")
        return

    _display_bulk_summary(results)
    _display_bulk_table(results)

    save = console.input("\n[bold yellow]Save results to CSV? (y/n):[/bold yellow] ").strip().lower()
    if save == "y":
        out = report_gen.save_csv(results)
        console.print(f"[green]✓ Saved to:[/green] {out}")

def _display_bulk_summary(results):
    total    = len(results)
    counts   = {"POSITIVE": 0, "NEGATIVE": 0, "NEUTRAL": 0}
    for r in results:
        counts[r["sentiment"]] += 1

    pos_pct = counts["POSITIVE"] / total * 100
    neg_pct = counts["NEGATIVE"] / total * 100
    neu_pct = counts["NEUTRAL"]  / total * 100

    # Overall mood
    if pos_pct >= 60:
        mood, mood_color, mood_emoji = "GREAT VIBES", "green",  ""
    elif pos_pct >= 40:
        mood, mood_color, mood_emoji = "MIXED FEELINGS", "yellow", ""
    else:
        mood, mood_color, mood_emoji = "NEEDS IMPROVEMENT", "red",  ""

    console.print("\n[bold]Event Mood Summary[/bold]")
    console.print(f"[bold white]Total Responses:[/bold white] {total}")
    console.print(f"[green]Positive:[/green] {counts['POSITIVE']} ({pos_pct:.1f}%)")
    console.print(f"[yellow]Neutral:[/yellow]  {counts['NEUTRAL']}  ({neu_pct:.1f}%)")
    console.print(f"[red]Negative:[/red] {counts['NEGATIVE']} ({neg_pct:.1f}%)")
    console.print(f"[bold white]Overall Mood:[/bold white] [{mood_color}]{mood_emoji} {mood}[/{mood_color}]\n")

def _display_bulk_table(results, max_rows=10):
    color_map = {"POSITIVE": "green", "NEGATIVE": "red", "NEUTRAL": "yellow"}
    console.print(f"\n[bold]Individual Feedback (showing up to {max_rows})[/bold]\n")
    
    for i, r in enumerate(results[:max_rows], 1):
        color = color_map[r["sentiment"]]
        text_preview = r["text"][:80] + ("…" if len(r["text"]) > 80 else "")
        console.print(f"[dim]{i}.[/dim] {text_preview}")
        console.print(f"   [{color}]{r['sentiment']}[/{color}]  |  {r['compound']:+.3f}  |  {r['category']}")

    if len(results) > max_rows:
        console.print(f"\n[dim]… and {len(results) - max_rows} more rows (save to CSV to see all)[/dim]")



def show_help():
    console.print("\n[bold cyan]FestMood Help[/bold cyan]\n")
    console.print("[white]This tool uses [bold]VADER Sentiment Analysis[/bold] — a lexicon and rule-based")
    console.print("model tuned for social media and short feedback.[/white]\n")
    console.print("[bold]How scores work:[/bold]")
    console.print("  compound ≥  0.05  →  POSITIVE")
    console.print("  compound ≤ −0.05  →  NEGATIVE")
    console.print("  otherwise          →  NEUTRAL\n")
    console.print("[bold]CSV format:[/bold]")
    console.print("  Your CSV should have a column named [bold yellow]feedback[/bold yellow]")
    console.print("  Optional: name, event, timestamp\n")
    console.print("[bold]Example CSV row:[/bold]")
    console.print('  feedback')
    console.print('  "The music was absolutely incredible!"\n')

def main():
    console.print("\n[bold cyan]Fest Mood[/bold cyan]")
    console.print("[dim]Know the mood of participants through feedback[/dim]\n")
    
    analyzer   = FeedbackAnalyzer()
    report_gen = ReportGenerator()

    while True:
        print_menu()
        try:
            choice = console.input("\n[bold yellow]Enter choice:[/bold yellow] ").strip()
        except (KeyboardInterrupt, EOFError):
            break

        if   choice == "1": single_analysis_mode(analyzer)
        elif choice == "2": bulk_analysis_mode(analyzer, report_gen)
        elif choice == "0":
            console.print("\n[bold cyan]Thanks for using FestMood![/bold cyan]\n")
            sys.exit(0)
        else:
            console.print("[red]Invalid choice. Please enter 0–2.[/red]")

if __name__ == "__main__":
    main()
