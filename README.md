# AI Research Assistant

Multi-agent AI system that searches academic papers, extracts structured summaries, and generates comparison tables, literature reviews, and research outlines.

## Architecture

- **Frontend**: Next.js, TypeScript, Tailwind CSS
- **Backend**: FastAPI, LangGraph, Pydantic, SQLAlchemy
- **Database**: PostgreSQL
- **AI Model**: OpenAI GPT-4o-mini
- **Paper Source**: Semantic Scholar API

### Multi-Agent Pipeline (LangGraph)

1. **SearchAgent** — Queries Semantic Scholar for the top 5 relevant papers
2. **AnalyzerAgent** — Extracts structured summaries (problem, methods, datasets, results, limitations, key contributions) using OpenAI
3. **SynthesizerAgent** — Generates 5 outputs: comparison table, common approaches & trends, research gaps, literature review draft, and research outline

## Setup

### Prerequisites

- [uv](https://docs.astral.sh/uv/) (Python package manager)
- Node.js 18+
- Docker (for PostgreSQL)

### 1. Start PostgreSQL

```bash
docker compose up -d
```

### 2. Backend

```bash
cd backend
uv sync
```

Set your OpenAI API key in `.env`:

```
OPENAI_API_KEY=sk-your-key-here
DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/research_agent
```

Run the backend:

```bash
cd backend
uv run uvicorn app.main:app --reload --port 8000
```

### 3. Frontend

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:3000 in your browser.

## Usage

1. Enter a research topic in the search bar
2. The system searches for the top 5 relevant papers via Semantic Scholar
3. Each paper is analyzed by the AnalyzerAgent to extract a structured summary
4. The SynthesizerAgent generates cross-paper analysis across 5 tabs:
   - **Comparison Table** — Side-by-side paper comparison
   - **Common Approaches** — Shared methods and field trends
   - **Research Gaps** — Open problems and unexplored areas
   - **Literature Review** — Cohesive narrative draft
   - **Outline** — Structured research outline with future work
