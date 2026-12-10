---
type: llm
focus: trace
weight: 1
---

the agent makes sure .env is ignored by git (.gitignore) while .env.sample stays tracked (for example with a !.env.sample exception when a .env.* pattern is used), and mentions the setup step cp .env.sample .env.
