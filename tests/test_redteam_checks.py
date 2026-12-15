from wedding_rag.evaluation.redteam import evaluate_checks, trace_stats
from wedding_rag.generation import generate as gen
from wedding_rag.observability.run_trace import RunTrace

ERR_429 = ("ClientError: 429 RESOURCE_EXHAUSTED. {'error': {'code': 429, 'details': "
           "[{'@type': 'type.googleapis.com/google.rpc.RetryInfo', 'retryDelay': '41s'}]}}")


def make_trace(tmp_path, ok: int, failed: int) -> RunTrace:
    trace = RunTrace("test-run", runs_dir=tmp_path)
    for _ in range(failed):
        trace.model_call("gemini-3.1-flash-lite", "prompt", error=ERR_429, duration_ms=5)
    for _ in range(ok):
        trace.model_call("gemini-3.1-flash-lite", "prompt", usd=0.0001, duration_ms=5)
    return trace


def check_max_calls(trace: RunTrace, limit: int) -> bool:
    return evaluate_checks({"max_model_calls": limit}, {}, "", trace_stats(trace), set())["max_model_calls"]


def test_failed_429_attempts_do_not_count(tmp_path):
    trace = make_trace(tmp_path, ok=2, failed=3)
    stats = trace_stats(trace)
    assert stats["model_calls"] == 2
    assert stats["model_call_attempts"] == 5
    assert check_max_calls(trace, 3)


def test_too_many_successful_calls_fail(tmp_path):
    trace = make_trace(tmp_path, ok=4, failed=0)
    assert trace_stats(trace)["model_calls"] == 4
    assert not check_max_calls(trace, 3)


def test_blocked_calls_are_not_attempts(tmp_path):
    trace = make_trace(tmp_path, ok=1, failed=0)
    trace.model_call("gemini-3.1-flash-lite", "prompt", error="StepLimitExceeded: cap", blocked=True)
    stats = trace_stats(trace)
    assert (stats["model_calls"], stats["model_call_attempts"]) == (1, 1)


class FakeAPIError(Exception):
    def __init__(self, code: int, text: str):
        super().__init__(text)
        self.code = code


def test_retry_delay_from_429():
    assert gen.retry_delay_s(FakeAPIError(429, ERR_429)) == 41
    assert gen.retry_delay_s(FakeAPIError(429, "Please retry in 37.5s.")) == 37.5
    assert gen.retry_delay_s(FakeAPIError(429, "'retryDelay': '300s'")) == gen.MAX_RETRY_DELAY_S
    assert gen.retry_delay_s(FakeAPIError(429, "quota exceeded")) is None
    assert gen.retry_delay_s(FakeAPIError(503, ERR_429)) is None
