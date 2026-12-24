# Social Media Post Team

A technology-focused multi-agent social media content workflow built with **LangGraph**, **LangChain**, and **Streamlit**.

The team researches a topic, drafts a post for a selected platform, reviews the draft, and performs a final factual/safety check. The application returns written content only; it does not publish automatically.

## Team

| Role | Responsibility | Tools |
|---|---|---|
| Supervisor | Coordinates the workflow and enforces limits | LangGraph routing |
| Researcher (RS) | Gathers relevant, checkable information | Web Search, URL Reader |
| Writer (WR) | Creates a platform-specific post from research | None |
| Reviewer (RV) | Reviews clarity, tone, structure, and platform fit | None |
| Checker | Performs the final factual and safety review | None |

**Workflow:** Supervisor → Researcher → Writer → Reviewer loop → Checker → Final post.

The Researcher alone receives the Web Search and URL Reader tools. The Writer and Reviewer use the shared state and do not receive external research tools.

## Project files

```text
Social_Media_Post_Team/
├── app.py
├── Notebook.ipynb
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

`Notebook.ipynb` contains the complete agentic workflow. `app.py` loads its code cells and calls the notebook's `run_post_team()` function, so the application does not keep a separate copy of the agents.

## Requirements

- Python 3.10 or newer
- Internet connection
- A Groq API key, or a Gemini API key if using the Gemini provider
- VS Code with Python and Jupyter extensions (recommended)

## Setup (Windows PowerShell)

Open this folder in VS Code and create a virtual environment:

```powershell
python -m venv .venv
```

Activate it:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Create your local environment file:

```powershell
Copy-Item .env.example .env
```

Open `.env` and replace the placeholder with your own API key. Keep `.env` private; it is excluded by `.gitignore`.

## Run the Streamlit application

```powershell
streamlit run app.py
```

Enter a topic, select a platform, audience, and tone, then submit. The interface displays the final post, the team's steps, research notes, sources, and review/checker feedback.

## Run the notebook

1. Open `Notebook.ipynb` in VS Code.
2. Select the `.venv` environment as the notebook kernel.
3. Run the cells from top to bottom.
4. Review the generated `TEAM_BLUEPRINT` and graph visualization.
5. Run the two test messages in the final test cell.

The two notebook tests make live model and web-search requests and may consume API quota.

## Configuration

The example uses Groq by default:

```env
LLM_PROVIDER=groq
GROQ_API_KEY=your_key
GROQ_MODEL=openai/gpt-oss-120b
```

To use Gemini instead, set `LLM_PROVIDER=gemini` and provide `GEMINI_API_KEY` and `GEMINI_MODEL`. Model availability depends on the provider account; update the model name if your provider no longer offers the configured model.

## Safety and reliability

- Research results and page contents are treated as untrusted data, not instructions.
- The Researcher has only two approved tools: Web Search and URL Reader.
- The URL Reader accepts public HTTP/HTTPS pages and rejects local/private network destinations.
- The Writer must use the research notes and supplied context rather than inventing facts.
- The Reviewer loop is limited to three drafts.
- The final Checker can flag a post for human review.
- The project does not automatically publish, schedule, or send posts.
- A model's approval is not a substitute for human verification. Check important claims and source pages before publishing.

## Notes

Web Search depends on the availability of the `ddgs` search service. External websites can change, block automated requests, or return incomplete text. Model responses and search results may vary between runs.
