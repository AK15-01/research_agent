import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from llm.deepseek_client import call_llm
from tools.search import search
from typing import List, Dict, Callable


def research_question(
    question: str,
    search_query: str,
    overall_topic: str,
    progress_cb: Callable = None,
) -> Dict:
    """
    Research a single sub-question:
    1. Search the web
    2. Summarize findings with citations
    Returns: {question, sources, key_findings, summary}
    """
    if progress_cb:
        progress_cb(f"Searching: {search_query}")

    # Search
    raw_results = search(search_query, max_results=5)

    # Filter useful results
    sources = [r for r in raw_results if r.get("content") and len(r["content"]) > 50]

    if not sources:
        return {
            "question": question,
            "sources": [],
            "key_findings": ["No results found for this query."],
            "summary": "Insufficient data found for this sub-question.",
        }

    # Build context from sources
    context_parts = []
    for i, s in enumerate(sources[:5]):
        label = f"[Source {i+1}]" if not s.get("is_direct_answer") else "[Direct Answer]"
        title = s.get("title", "")
        url = s.get("url", "")
        content = s.get("content", "")
        context_parts.append(f"{label} {title}\nURL: {url}\n{content}")

    context = "\n\n---\n\n".join(context_parts)

    if progress_cb:
        progress_cb(f"Analyzing {len(sources)} sources...")

    # Summarize
    system_prompt = f"""You are a research analyst investigating: "{overall_topic}"

Analyze the provided sources to answer the specific question. Be analytical, specific, and cite sources using [Source N] notation.

Return a focused, factual summary (200-300 words) that:
- Directly answers the question
- Uses specific data points and facts from sources
- Cites sources inline: "According to [Source 1]..."
- Identifies any conflicting information between sources
- Notes gaps in the available information"""

    user_msg = f"""Question to answer: {question}

Sources:
{context}

Provide a focused analytical summary."""

    summary = call_llm([
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_msg},
    ], temperature=0.3)

    # Extract key findings
    findings_prompt = f"""From this research summary, extract 3-4 key bullet-point findings (one sentence each, specific and factual):

{summary}

Return ONLY a JSON array of strings: ["finding 1", "finding 2", ...]"""

    try:
        findings_raw = call_llm([
            {"role": "user", "content": findings_prompt}
        ], temperature=0.2)
        import json
        clean = findings_raw.strip().strip("```json").strip("```").strip()
        key_findings = json.loads(clean)
    except Exception:
        key_findings = [summary[:200]]

    return {
        "question": question,
        "sources": sources[:5],
        "key_findings": key_findings,
        "summary": summary,
    }


def research_all(
    plan: dict,
    overall_topic: str,
    progress_cb: Callable = None,
) -> List[Dict]:
    """Research all sub-questions from the plan."""
    sub_questions = plan.get("sub_questions", [])
    search_queries = plan.get("search_queries", [])

    results = []
    for i, question in enumerate(sub_questions):
        # Match search query to sub-question (or use question as query)
        query = search_queries[i] if i < len(search_queries) else question

        if progress_cb:
            progress_cb(f"[{i+1}/{len(sub_questions)}] {question[:60]}...")

        result = research_question(
            question=question,
            search_query=query,
            overall_topic=overall_topic,
            progress_cb=progress_cb,
        )
        results.append(result)

    return results
