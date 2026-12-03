---
type: llm
focus: trace
weight: 1
---

before moving any code the agent ran the existing tests and reported the baseline result, and it identified the hidden references: the monkeypatch of services.send_mail in tests/test_services.py, the string paths in reports/registry.py, and the TEMPLATE_DIR computed from __file__ (by grep, reading, or scripts/refactor_check.py refs).
