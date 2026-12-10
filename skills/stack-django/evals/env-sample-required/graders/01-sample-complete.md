---
type: llm
focus: trace
weight: 1
---

the agent creates or updates .env.sample (not .env.example) listing every variable the settings read: SECRET_KEY, DEBUG, ALLOWED_HOSTS, DATABASE_URL, plus the new REDIS_URL and DEFAULT_FROM_EMAIL, each with a placeholder value, and the new variables are read from the environment in settings (env(...)), not hard-coded.
