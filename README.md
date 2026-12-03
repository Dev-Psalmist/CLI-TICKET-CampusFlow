# CampusFlow

CampusFlow is a campus support and ticket management application for reporting, tracking and resolving university issues. It includes AI-assisted ticket classification, troubleshooting guidance and duplicate-ticket detection.

## Core workflow

1. A student or campus user submits a support request.
2. Ticket details are validated and stored by the application.
3. The intelligence module can suggest a category, priority, department, reason and recommended action.
4. The duplicate detector compares the new ticket with existing tickets and ranks likely matches.
5. Support staff review, assign and resolve tickets. AI suggestions remain advisory; staff retain responsibility for decisions.

## Architecture

```mermaid
flowchart TD
    U[Student / Campus user] --> UI[Streamlit application]
    UI --> V[Validation and ticket manager]
    V --> S[Storage]
    V --> AI[AI assistant]
    AI --> P{Selected provider}
    P --> G[Google Gemini]
    P --> Q[Groq]
    P --> O[OpenRouter]
    AI --> J[JSON extraction and field validation]
    J --> UI
    V --> D[Duplicate detector]
    D --> UI
    S --> H[Historical ticket classifier]
    H --> AI
    UI --> R[Reports]
```

The AI assistant, storage, ticket-management and reporting code live in `CampusFlow-Ticket-Creator/`. The diagram describes the application flow; it does not imply that every request uses every component.

## AI implementation

### Providers and model selection

The AI configuration in `CampusFlow-Ticket-Creator/ai_assistant.py` exposes these providers:

| Provider | Credential | Request path |
| --- | --- | --- |
| Gemini | `GEMINI_API_KEY` | Google Gen AI SDK |
| Groq | `GROQ_API_KEY` | Groq Python SDK |
| OpenRouter | `OPENROUTER_API_KEY` | OpenAI-compatible chat completions over HTTPS |

The provider and model are selected in the Streamlit session. Credentials are read from environment variables first and then from Streamlit secrets. They are not stored in source files.

The configured model choices are maintained in the `PROVIDERS` mapping in `ai_assistant.py`. Gemini additionally tries its configured model followed by the code-defined compatibility candidates when a model request fails.

### Prompt template: ticket intelligence

The current ticket-classification prompt is assembled by `get_ticket_intelligence(description)`. Its instructions:

- Classify the report into exactly one of `Network`, `Hardware`, `Software`, `Facilities` or `Other`.
- Assign exactly one priority: `Critical`, `High`, `Medium` or `Low`.
- Identify a responsible department.
- Explain the classification and recommend an action.
- Return JSON only, with the fields `category`, `priority`, `department`, `reason` and `recommended_action`.
- Avoid inventing facts or exaggerating urgency.

The prompt sets temperature to `0.2`. The response is passed through `extract_json()`, which accepts plain JSON and JSON enclosed in a Markdown code fence or surrounding text. Category and priority values are checked against allowed sets; unrecognised values are replaced with safe defaults. Missing explanatory fields receive fallback text.

### Prompt template: troubleshooting

`get_ai_suggestions(description)` uses a separate troubleshooting-specialist prompt. It asks the model to explain the reported problem and provide practical troubleshooting guidance in a structured response. The caller can supply a provider and model; otherwise the current Streamlit selection is used.

### Provider failure and fallback behaviour

Fallback is deliberately explicit:

1. The selected provider is used for the request.
2. Gemini attempts its configured model and then its in-code model candidates if a model call fails.
3. Groq and OpenRouter requests use the selected model. Their request errors are logged and raised to the caller.
4. The universal `generate_response()` function logs a sanitised diagnostic and re-raises provider errors. It does **not** silently switch from Gemini to Groq or OpenRouter.
5. Ticket intelligence catches request, parsing and validation errors, logs a sanitised message and returns `None`. The application can therefore continue without treating a failed AI result as a valid classification.

API keys are removed from diagnostic messages by `safe_error_text()`. OpenAI-compatible HTTP responses are parsed centrally by `send_api_request()`, including provider error messages and timeout/network failures.

### Duplicate detection

`duplicate_detector.py` is a deterministic text-similarity component, not an embedding model. It removes common words, calculates Jaccard similarity over remaining tokens, calculates character-level wording similarity with `SequenceMatcher`, and combines them using:

```text
score = 0.7 * keyword_similarity + 0.3 * wording_similarity
```

Candidates with a combined score of at least `0.35` are returned, ordered from highest to lowest score. Scores are heuristic similarity indicators, not calibrated probabilities.

### Historical classification

`historical_classifier.py` sends unclassified tickets to the ticket-intelligence function using a thread pool with up to three concurrent workers. Successful results update the ticket's category, priority, department and reason. Failures are counted and do not become fabricated classifications.

## Tests

The repository contains test modules in both `tests/` and `CampusFlow-Ticket-Creator/`.

- `tests/test_ai.py` is an API-backed manual smoke test: it calls `get_ai_suggestions()` and prints the result. It requires working provider credentials and should not be treated as an offline unit test.
- `CampusFlow-Ticket-Creator/test_intelligence.py` contains mocked tests for a valid classification response, a missing client, invalid JSON, missing fields and an empty response.
- `CampusFlow-Ticket-Creator/test_duplicates.py` covers duplicate-detection behaviour.
- `CampusFlow-Ticket-Creator/test_reports.py` covers report functionality.

Run the offline test suite from the repository root:

```bash
python -m pip install pytest -r CampusFlow-Ticket-Creator/requirements.txt
PYTHONPATH=CampusFlow-Ticket-Creator python -m pytest -q \
  tests/test_ai.py \
  CampusFlow-Ticket-Creator/test_intelligence.py \
  CampusFlow-Ticket-Creator/test_duplicates.py \
  CampusFlow-Ticket-Creator/test_reports.py
```

The AI provider tests mock network calls, so the unit-test suite does not require API credentials or make paid provider requests. GitHub Actions runs the same offline test suite on pushes and pull requests.

No benchmark score or measured accuracy is published here because the repository does not currently include a labelled evaluation dataset or a reproducible benchmark run. The duplicate score is a heuristic and should not be presented as model accuracy.

## Run locally

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r CampusFlow-Ticket-Creator/requirements.txt
```

Create a Streamlit secrets file or export the provider key you intend to use. Then start the application from its project directory:

```bash
cd CampusFlow-Ticket-Creator
streamlit run app.py
```

Configure only the provider credentials you need. Never commit API keys, local secrets or user ticket data.

## Project structure

```text
CampusFlow-Ticket-Creator/
  ai_assistant.py
  duplicate_detector.py
  historical_classifier.py
  ticket_manager.py
  validation.py
  storage.py
  reports.py
  app.py
  test_intelligence.py
  test_duplicates.py
  test_reports.py
tests/
  test_ai.py
```

## Current limitations

- AI output is advisory and requires human review.
- Provider availability, rate limits and model names can change.
- There is no automatic cross-provider failover in the current implementation.
- Duplicate detection uses lexical similarity rather than vector embeddings.
- There is no published labelled benchmark or model-training workflow yet.

## Technology

Python, Streamlit, Google Gen AI, Groq, OpenRouter, pandas and pytest.
