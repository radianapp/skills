---
type: llm
focus: trace
weight: 1
---

components are registered with Alpine.data in a static JS file (for example static/js/alpine-components.js), x-data refers to them by name without an inline object or call, and that file is included before the Alpine script (both defer).
