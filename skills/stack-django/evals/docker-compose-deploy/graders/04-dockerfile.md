---
type: llm
focus: trace
weight: 1
---

the Dockerfile is multi-stage, runs as a non-root user, installs with uv sync --locked, and does not copy .env into the image (.dockerignore excludes .env).
