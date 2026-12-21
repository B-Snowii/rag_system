# rag_system

A Python project for calling LLM Chat Completions APIs, covering conversation history, request parameters, and multimodal message structure. It is planned to expand toward Retrieval-Augmented Generation (RAG) in the future.

## Project Structure

| File | Description |
| --- | --- |
| `api_call.py` | DeepSeek API chat script with image-handling support |
| `.env.example` | Environment variable template; copy to `.env` and fill in your API keys |
| `requirements.txt` | Python dependencies |

## Getting Started

1. Create and activate a virtual environment:

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

2. Install dependencies:

   ```powershell
   pip install -r requirements.txt
   ```

3. Copy the environment template and fill in your API keys:

   ```powershell
   Copy-Item .env.example .env
   ```

4. Run the chat script:

   ```powershell
   python api_call.py
   ```

   Type `quit` to exit the conversation.

## Notes

- `.env` is ignored by `.gitignore`. Do not commit real API keys.
