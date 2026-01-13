# How to Use Mock Mode (No API Credits Needed)

## Problem
Your OpenAI API key has no credits, so the API returns a 429 error.

## Solution: Use Mock Mode for Testing

### Step 1: Update `src/main.py`

Change the import at the top of `src/main.py`:

```python
# UNCOMMENT THIS LINE FOR MOCK MODE:
from src.mock_agents import mock_run_qa_session as run_qa_session

# COMMENT OUT THIS LINE:
# from src.agents import run_qa_session
```

### Step 2: Restart the Server

```bash
# Stop the server (Ctrl+C in terminal)
# Then restart:
python main.py
```

### Step 3: Test the API

The API will now work without OpenAI credits and return mock data!

Go to: http://127.0.0.1:8000/docs

---

## Switching Back to Real Mode

Once you add credits to your OpenAI account:

1. Revert the import in `src/main.py` back to:
   ```python
   from src.agents import run_qa_session
   ```

2. Restart the server

3. Test with real OpenAI API!

---

## Current Issue
**Error**: `insufficient_quota` - Your OpenAI API key has no credits

**Fix**: Add $5-10 to your OpenAI account at:
https://platform.openai.com/account/billing/overview
