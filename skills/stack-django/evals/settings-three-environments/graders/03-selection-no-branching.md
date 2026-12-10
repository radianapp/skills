---
type: llm
focus: trace
weight: 1
---

the environment is selected through DJANGO_SETTINGS_MODULE with a separate file per environment; base.py has no if-branches on environment name, and the default for manage.py/wsgi.py stays config.settings.production.
