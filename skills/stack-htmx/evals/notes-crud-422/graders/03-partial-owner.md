---
type: llm
focus: trace
weight: 1
---

fragments use {% partialdef %} / 'template#name' rendering (or clearly named fragment templates) and every query for edit and delete filters by owner with get_object_or_404 (404 for another user's note).
