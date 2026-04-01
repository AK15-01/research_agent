from dataclasses import dataclass, field
from typing import List, Dict, Optional
from datetime import datetime


@dataclass
class ResearchSession:
    query: str
    created_at: str = field(default_factory=lambda: datetime.now().strftime("%Y-%m-%d %H:%M"))

    # Planner output
    research_plan: List[str] = field(default_factory=list)
    sub_questions: List[str] = field(default_factory=list)

    # Research output: list of {question, sources, summary}
    research_results: List[Dict] = field(default_factory=list)

    # All sources found
    all_sources: List[Dict] = field(default_factory=list)

    # Summarizer output
    draft_report: str = ""

    # Critic output
    critique: str = ""
    quality_score: int = 0
    needs_revision: bool = False

    # Final output
    final_report: str = ""
    status: str = "idle"  # idle | planning | researching | summarizing | critiquing | done | error
    current_step: str = ""
    error: str = ""


def new_session(query: str) -> ResearchSession:
    return ResearchSession(query=query)
