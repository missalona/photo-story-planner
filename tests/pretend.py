"""A pretend Claude: the real Claude library talks to a small function and not to the internet."""

import json

import anthropic
import httpx2

GOOD = {"reason": "The places are different.", "style": "push in", "movement": "The camera moves slowly to the crib."}


def pretend(answer=GOOD, stop_reason="end_turn", status=200, seen=None):
    """A Claude client that always gets the same answer. `seen` collects what was sent."""
    def reply(request):
        if seen is not None:
            seen.append(json.loads(request.content))
        if status == "silent":
            raise httpx2.ReadTimeout("no answer", request=request)
        if status != 200:
            return httpx2.Response(status, json={"type": "error", "error": {"type": "error", "message": "pretend"}})
        text = answer if isinstance(answer, str) else json.dumps(answer)
        return httpx2.Response(200, json={
            "id": "msg_1", "type": "message", "role": "assistant", "model": "claude-haiku-5-5",
            "content": [{"type": "thinking", "thinking": "", "signature": "x"}, {"type": "text", "text": text}],
            "stop_reason": stop_reason, "stop_sequence": None,
            "usage": {"input_tokens": 1000, "output_tokens": 200},
        })
    http = anthropic.DefaultHttpxClient(transport=httpx2.MockTransport(reply))
    return anthropic.Anthropic(api_key="pretend", max_retries=0, http_client=http)
