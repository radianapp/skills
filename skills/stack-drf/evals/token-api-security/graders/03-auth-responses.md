---
type: llm
focus: trace
weight: 1
---

unauthenticated requests produce 401 with WWW-Authenticate (TokenAuthentication listed before SessionAuthentication, fixing the order in settings) and revoke returns 204 without a body.
