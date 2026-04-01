# ⬡ ResearchMind — Multi-Agent Research System

> Input any question → Get a fully researched, cited, quality-checked report  
> Powered by **DeepSeek** (LLM) + **Tavily** (real-time web search) + **Streamlit**

---

## ✨ What It Does

1. **Planner Agent** — breaks your question into 4 sub-questions + optimized search queries
2. **Research Agent** — searches the web in real-time, summarizes each source with citations
3. **Summarizer Agent** — synthesizes all findings into a structured 1,500–2,500 word report
4. **Critic Agent** — scores the report (1–10), identifies gaps, auto-revises if score < 7

**Output:** Markdown report with citations + downloadable HTML

---

## 🚀 Quick Start

```bash
git clone https://github.com/yourname/researchmind
cd researchmind

pip install -r requirements.txt

streamlit run app.py
```

Add your API keys in the sidebar, type a research question, click **Start Research**.

---

## ☁️ Deploy to Streamlit Cloud

1. Push to GitHub
2. Go to [share.streamlit.io](https://share.streamlit.io) → connect repo
3. Main file: `app.py`
4. Add secrets:
```toml
DEEPSEEK_API_KEY = "sk-..."
TAVILY_API_KEY = "tvly-..."
```

---

## 🔑 API Keys

| Service | Get key | Free tier |
|---|---|---|
| DeepSeek | [platform.deepseek.com](https://platform.deepseek.com) | ~$0.01/report |
| Tavily | [tavily.com](https://tavily.com) | 1,000 searches/month |

> **Tavily is optional** — falls back to DuckDuckGo (no key needed, less reliable)

---

## 📁 Architecture

```
research_agent/
├── app.py                    ← Streamlit UI
├── agents/
│   ├── planner.py            ← Breaks query into sub-questions + search queries
│   ├── researcher.py         ← Searches web, summarizes per sub-question
│   ├── summarizer.py         ← Synthesizes all findings into report
│   └── critic.py             ← Scores, critiques, revises report
├── tools/
│   └── search.py             ← Tavily API + DuckDuckGo fallback
├── memory/
│   └── session_store.py      ← Session state dataclass
├── utils/
│   └── formatter.py          ← Markdown → HTML export
└── llm/
    └── deepseek_client.py    ← DeepSeek API with retry logic
```

## 🧠 How the Multi-Agent Pipeline Works

```
User Query
    ↓
Planner Agent
  → Generates 4 sub-questions
  → Generates 5 optimized search queries
  → Defines report structure
    ↓
Research Agent (runs per sub-question)
  → Searches web via Tavily
  → Reads top 5 sources
  → Summarizes with [Source N] citations
  → Extracts 3-4 key findings
    ↓
Summarizer Agent
  → Synthesizes all sub-research
  → Writes structured report (1500-2500 words)
  → Appends references list
    ↓
Critic Agent
  → Scores report 1-10
  → Identifies gaps and issues
  → Auto-revises if score < 7
    ↓
Final Report (Markdown + HTML export)
```

---

## 📈 Roadmap

- [ ] PDF export (via WeasyPrint)
- [ ] Vector DB memory for multi-session context
- [ ] Multi-model cross-validation (DeepSeek + GPT-4)
- [ ] Scheduled research (weekly market reports)
- [ ] SQL database as data source
