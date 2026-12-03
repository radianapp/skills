---
type: llm
focus: outcome
weight: 4
---

Dockerfile uses multi-stage build, a pinned (non-latest) base image, a non-root USER, and does not COPY any .env file or set secrets with ARG or ENV.
