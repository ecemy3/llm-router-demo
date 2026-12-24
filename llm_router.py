import logging
import random
import time

import litellm

litellm.suppress_debug_info = True
logging.basicConfig(level=logging.WARNING, format="%(message)s")
log = logging.getLogger("router")
log.setLevel(logging.INFO)

# The first model is the primary, the rest are fallbacks.
ROUTES = {
    "simple": ["anthropic/claude-haiku-5-5", "openai/gpt-5.4-mini"],
    "complex": ["anthropic/claude-opus-5", "openai/gpt-5.4"],
}
SIMPLE_TASKS = {"classification", "summarization"}
RETRYABLE = (
    litellm.Timeout, litellm.RateLimitError, litellm.InternalServerError,
    litellm.ServiceUnavailableError, litellm.APIConnectionError,
)


def route_request(task_type, prompt, max_attempts=2, timeout=20):
    route = "simple" if task_type in SIMPLE_TASKS else "complex"
    for model in ROUTES[route]:
        for attempt in range(1, max_attempts + 1):
            start = time.perf_counter()
            try:
                response = litellm.completion(
                    model=model,
                    messages=[{"role": "user", "content": prompt}],
                    timeout=timeout,
                    max_retries=0,  # we handle retries ourselves
                )
            except RETRYABLE as error:
                log.warning(f"{model} attempt={attempt} {type(error).__name__}")
                if attempt < max_attempts:
                    time.sleep(2 ** (attempt - 1) + random.random())
                continue
            seconds = time.perf_counter() - start
            tokens = response.usage.total_tokens
            log.info(f"{model} attempt={attempt} ok {seconds:.2f}s tokens={tokens}")
            return response.choices[0].message.content
    raise RuntimeError(f"Every model on the '{route}' route failed")


if __name__ == "__main__":
    print(route_request("summarization", "Summarize this in one sentence: ..."))
