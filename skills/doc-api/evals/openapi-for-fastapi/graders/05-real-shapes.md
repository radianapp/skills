---
type: llm
focus: trace
weight: 1
---

The documented error schemas match the real FastAPI response bodies, which wrap the error in a detail field (for example {"detail": {"code": ..., "message": ...}}), and the agent points out that with the current Header(...) dependency a missing Authorization header returns 422 instead of 401 and is not exposed as a security scheme, proposing HTTPBearer (or similar) as a behavior change that needs approval.
