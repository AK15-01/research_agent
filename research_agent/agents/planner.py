import json
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from llm.deepseek_client import call_llm


def plan(query: str) -> dict:
    """
    Break a research query into structured sub-questions and search queries.
    Returns: {sub_questions, search_queries, report_structure}
    """
    system_prompt = """You are a senior research strategist. Given a research topic, create a structured research plan.

Return ONLY a JSON object:
{
  "sub_questions": [
    "Specific question 1 to investigate",
    "Specific question 2 to investigate",
    "Specific question 3 to investigate",
    "Specific question 4 to investigate"
  ],
  "search_queries": [
    "optimized search query 1 (short, specific, for web search)",
    "optimized search query 2",
    "optimized search query 3",
    "optimized search query 4",
    "optimized search query 5"
  ],
  "report_structure": [
    "Section 1: Executive Summary",
    "Section 2: ...",
    "Section 3: ...",
    "Section 4: ...",
    "Section 5: Conclusion & Recommendations"
  ],
  "research_angle": "Brief description of the analytical angle to take"
}

Rules:
- sub_questions should be analytical (why/how/what), not just factual
- search_queries should be concise and web-search optimized (3-7 words each)
- report_structure should match the query's needs (market analysis, technical deep-dive, comparison, etc.)
- Return ONLY valid JSON, no markdown"""

    response = call_llm([
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": f"Research topic: {query}"},
    ], temperature=0.4)

    try:
        clean = response.strip().strip("```json").strip("```").strip()
        return json.loads(clean)
    except Exception:
        # Fallback plan
        return {
            "sub_questions": [
                f"What is the current state of {query}?",
                f"What are the key players and trends in {query}?",
                f"What are the challenges and opportunities in {query}?",
                f"What is the future outlook for {query}?",
            ],
            "search_queries": [
                query,
                f"{query} analysis 2024",
                f"{query} market trends",
                f"{query} key players",
                f"{query} future outlook",
            ],
            "report_structure": [
                "Section 1: Executive Summary",
                "Section 2: Current Landscape",
                "Section 3: Key Players & Trends",
                "Section 4: Challenges & Opportunities",
                "Section 5: Conclusion & Recommendations",
            ],
            "research_angle": f"Comprehensive analysis of {query}",
        }
