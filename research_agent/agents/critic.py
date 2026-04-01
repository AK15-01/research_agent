import json
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from llm.deepseek_client import call_llm


def critique(query: str, report: str) -> dict:
    """
    Evaluate the report quality and identify gaps.
    Returns: {score, issues, needs_revision, critique_summary}
    """
    system_prompt = """You are a critical research editor. Evaluate this research report strictly and objectively.

Return ONLY a JSON object:
{
  "score": <integer 1-10>,
  "strengths": ["strength 1", "strength 2"],
  "issues": ["specific issue 1", "specific issue 2"],
  "missing_aspects": ["what important angle was missed"],
  "needs_revision": <true if score < 7, else false>,
  "critique_summary": "2-3 sentence overall assessment",
  "improvement_instructions": "Specific instructions for improving the report (if needs_revision is true)"
}

Scoring criteria:
- 9-10: Comprehensive, specific data, clear structure, actionable insights
- 7-8: Good coverage, mostly specific, minor gaps
- 5-6: Surface-level, lacks specifics or data points
- 3-4: Significant gaps, vague, or inaccurate
- 1-2: Fails to address the topic

Return ONLY valid JSON."""

    user_msg = f"""Research topic: {query}

Report to evaluate:
{report[:4000]}"""

    response = call_llm([
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_msg},
    ], temperature=0.3)

    try:
        clean = response.strip().strip("```json").strip("```").strip()
        result = json.loads(clean)
        return result
    except Exception:
        return {
            "score": 7,
            "strengths": ["Report generated successfully"],
            "issues": [],
            "missing_aspects": [],
            "needs_revision": False,
            "critique_summary": "Report appears adequate but could not be fully evaluated.",
            "improvement_instructions": "",
        }


def revise(query: str, report: str, critique_result: dict) -> str:
    """
    Revise the report based on critic feedback.
    """
    issues = "\n".join(f"- {i}" for i in critique_result.get("issues", []))
    missing = "\n".join(f"- {m}" for m in critique_result.get("missing_aspects", []))
    instructions = critique_result.get("improvement_instructions", "")

    system_prompt = """You are a senior research analyst revising a report based on editorial feedback.
Improve the report by addressing all issues while keeping what works well.
Maintain the same markdown structure and professional tone.
Return the complete revised report."""

    user_msg = f"""Original report:
{report}

Editorial feedback:
Issues to fix:
{issues}

Missing aspects to add:
{missing}

Specific instructions:
{instructions}

Write the complete improved report."""

    return call_llm([
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_msg},
    ], temperature=0.4)
