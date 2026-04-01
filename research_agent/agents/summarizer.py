import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from llm.deepseek_client import call_llm
from typing import List, Dict


def summarize(
    query: str,
    research_results: List[Dict],
    report_structure: List[str],
    research_angle: str,
) -> str:
    """
    Synthesize all research results into a structured report.
    Returns markdown-formatted report string.
    """
    # Compile all findings
    findings_block = ""
    all_sources = []

    for i, r in enumerate(research_results):
        findings_block += f"\n## Sub-question {i+1}: {r['question']}\n"
        findings_block += f"Summary: {r['summary']}\n"
        findings_block += "Key findings:\n"
        for f in r.get("key_findings", []):
            findings_block += f"- {f}\n"

        for s in r.get("sources", []):
            if s.get("url") and not s.get("is_direct_answer"):
                all_sources.append(s)

    # Deduplicate sources by URL
    seen_urls = set()
    unique_sources = []
    for s in all_sources:
        if s["url"] not in seen_urls:
            seen_urls.add(s["url"])
            unique_sources.append(s)

    # Build references section
    references = "\n## References\n"
    for i, s in enumerate(unique_sources[:15]):
        references += f"{i+1}. [{s.get('title', s['url'])}]({s['url']})\n"

    structure_str = "\n".join(f"- {s}" for s in report_structure)

    system_prompt = f"""You are a senior research analyst. Write a comprehensive, professional research report.

Topic: {query}
Research angle: {research_angle}

Required report structure:
{structure_str}

Guidelines:
- Write in clear, professional prose (not bullet points for main content)
- Use markdown formatting: ## for sections, **bold** for key terms
- Include specific data, statistics, and examples from the research
- Each section should be 150-250 words
- Executive Summary: 100-150 words, high-level overview
- Conclusion: include 3-5 actionable recommendations
- Use a confident, analytical tone
- Do NOT include a References section (it will be appended separately)"""

    user_msg = f"""Research findings to synthesize:

{findings_block}

Write the full report following the structure above."""

    report_body = call_llm([
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_msg},
    ], temperature=0.5)

    # Append references
    full_report = report_body.strip() + "\n\n---\n\n" + references

    return full_report
