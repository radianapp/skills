---
type: llm
focus: trace
weight: 1
---

tests that touch the database use the db fixture or @pytest.mark.django_db; login uses client.force_login; data is created with factories or fixtures in conftest.
