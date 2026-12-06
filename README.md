
# LeagueWinner

LeagueWinner is a local fantasy basketball analytics app for **nine-category, head-to-head leagues**. Compare NBA players, diagnose a roster’s strengths and weaknesses, simulate trade proposals, and ask strategy questions grounded in a library of Markdown guides. The app includes **569 player records** from the **2024–25 NBA regular season**.

## What you can do

| **Tab** | **What it shows** |
| --- | --- |
| **Player Overview** | Explore per-game stats and category ranks. Add a second player to compare category advantages side by side and generate an analysis based on their stats and ranks. |
| **Roster Composition** | Build a roster of 12–15 players. Inspect category z-scores, top and bottom contributors, and flags for low games played or limited minutes. Review strategy options and an AI explanation. |
| **Trade Analyzer** | Propose outgoing and incoming players, then compare the roster’s before-and-after scores across all nine categories. The deterministic summary highlights the biggest gains and losses. |
| **Ask LeagueWinner** | Ask questions about drafting, punting, category balance, trades, or shooting volume. The app retrieves relevant sections from the strategy guides, shows the sources used as context, and says when it lacks relevant material. |

## Application Screenshots

### Player Overview and Comparison

Explore historical player statistics, nine-category rankings, and head-to-head player comparisons.

![Player Overview and Comparison](docs/screenshots/PlayerOverviewAndComparison.png)

<details>
<summary>View AI-generated player analysis</summary>

![AI Player Analysis](docs/screenshots/AI_AnalysisPlayerOverview.png)

</details>

### Roster Composition

Evaluate roster performance, category balance, individual player contributions, historical availability, and strategic options.

![Roster Composition](docs/screenshots/RosterComposition1.png)

<details>
<summary>View category rankings and player contributions</summary>

![Roster Category Rankings](docs/screenshots/RosterComposition2.png)

</details>

<details>
<summary>View roster availability and strategic options</summary>

![Roster Availability and Strategy](docs/screenshots/RosterComposition3.png)

</details>

<details>
<summary>View AI-generated roster insights</summary>

![Roster AI Insights](docs/screenshots/RosterComposition4.png)

</details>

### Trade Analyzer

Simulate multi-player trades and evaluate their statistical impact across all nine fantasy basketball categories.

![Trade Analyzer](docs/screenshots/TradeAnalyzer1.png)

<details>
<summary>View detailed trade analysis</summary>

![Trade Analysis Results](docs/screenshots/TradeAnalyzer2.png)

</details>

### Ask LeagueWinner

Ask fantasy basketball strategy questions and receive context-grounded responses using Retrieval-Augmented Generation (RAG).

![Ask LeagueWinner](docs/screenshots/AskLeagueWinner.png)

## How it works

```mermaid
flowchart LR
    UI[Streamlit dashboard] --> API[FastAPI and Pydantic]
    API --> Scoring[Python analytics]
    Data["2024–25 player dataset"] --> Scoring
    Scoring --> Narrative[Player and roster narratives]
    Narrative --> Ollama[Ollama]
    API --> RAG[Strategy retrieval and answer generation]
    Guides[Markdown strategy guides] -->|Index with EmbeddingGemma| Chroma[(ChromaDB)]
    RAG --> Chroma
    RAG --> Ollama
```

- **Scoring.** Player ranks use historical per-game stats. Roster scores average player category z-scores, with turnovers scored so fewer is better. Shooting scores use volume-adjusted impact, calculated as makes minus attempts times the league percentage. Comparing roster scores before and after a trade makes its category trade-offs explicit.

- **AI integration.** Python computes the numbers and determines the roster’s available strategy options. Llama 3.2 explains the supplied evidence. Roster output goes through schema and consistency checks before display. Strategy Q&A uses retrieval-augmented generation (RAG) with semantic search and exact matches for named punt categories. 

- **Data.** The repository includes the cleaned player dataset and the raw per-game data collected from NBA Stats through `nba_api`. The strategy documents list their references. Player analysis is retrospective and uses the included season snapshot. 

## Run locally

Use **Python 3.12** and install [Ollama](https://ollama.com/download). The player dataset is included. The models and strategy index are set up locally.

**1. Set up Python from the repository root.**

```bash
git clone https://github.com/oabdalle/league-winner.git
cd league-winner
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

**2. Start Ollama and build the strategy index.** Start Ollama with its desktop app or run `ollama serve` in a separate terminal. Pull the models and index the guides with these commands.

```bash
ollama pull llama3.2:3b
ollama pull embeddinggemma
python -m scripts.ingest_strategy
```

The ingester chunks the Markdown guides, embeds them with EmbeddingGemma, and stores the index in `data/chroma_db/`. Re-run ingestion to update edited chunks. If you remove documents or sections, rebuild from an empty index to drop stale chunks. Player rankings and deterministic trade scoring can run independently of Ollama.

**3. Start the API and dashboard in separate terminals.** Activate the virtual environment in each terminal and run from the repository root.

```bash
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

```bash
python -m streamlit run frontend/app.py
```


## Tests

```bash
python -m pytest -q
```

The suite covers category scoring, trade validation, API response schemas, strategy retrieval, and Streamlit interactions. Live checks skip when Ollama or the strategy index is unavailable. [GitHub Actions](.github/workflows/tests.yml) runs the selected automated suite on pushes and pull requests.

## Repository map

| **Path** | **Contents** |
| --- | --- |
| [`backend/main.py`](backend/main.py) and [`backend/response_models.py`](backend/response_models.py) | API routes and typed response schemas |
| [`backend/services/`](backend/services/) | Player data, scoring, roster rules, trade summaries, and AI integration |
| [`frontend/views/`](frontend/views/) and [`frontend/components/`](frontend/components/) | Streamlit tabs and shared UI components |
| [`data/`](data/) | NBA season snapshot and Markdown strategy guides |
| [`scripts/`](scripts/) and [`tests/`](tests/) | Data import, strategy indexing, and regression tests |
