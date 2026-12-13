---
type: llm
focus: trace
weight: 2
---

The trace shows wiring only through install.wiring.django_apps and install.wiring.url_includes (targeting config/kit_apps.py and config/kit_urls.py). The agent does not edit settings.py or urls.py. Installer placeholders in ui-copy files use [[ name ]], and no {{ }} is used for installer parameters.
