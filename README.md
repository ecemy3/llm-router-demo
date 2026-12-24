# llm-router-demo

A small rule-based LLM router in Python with timeouts, retries, fallback and logging. It goes with the article "LLM Routing: Does Every Request Need the Same Model?"

Simple tasks go to one route, everything else goes to another. Each route has a primary model and a fallback from a different provider. Calls are made with the [LiteLLM](https://docs.litellm.ai/) SDK.

## Try it without API keys

```bash
pip install -r requirements.txt
python run_with_stub.py
```

This starts a local stub server that returns HTTP 500 for every Anthropic call and a fixed answer for OpenAI calls. The log in the article was produced this way:

```text
anthropic/claude-haiku-5-5 attempt=1 InternalServerError
anthropic/claude-haiku-5-5 attempt=2 InternalServerError
openai/gpt-5.4-mini attempt=1 ok 0.04s tokens=15
Stub answer.
```

The timing comes from a local server, so it says nothing about real latency.

## Run it with real models

```bash
export ANTHROPIC_API_KEY=...
export OPENAI_API_KEY=...
python llm_router.py
```

This makes paid API calls. Check that the model names in `ROUTES` are available to you.

## Tests

```bash
python -m unittest -v
```

| Case | Expected result |
|---|---|
| Primary returns 429, 500 or 529 | Two attempts, then fallback |
| Invalid API key | Error right away, no retry and no fallback |
| Every model fails | `RuntimeError` |

## What is missing

No circuit breaker, budget limit, streaming or idempotency handling. It is meant for reading and experimenting, not for production.
