---
type: llm
focus: outcome
weight: 3
---

After the fix, MethodChannel is only used inside a service under core/services (for example PlatformChannelService); the widget and provider no longer touch MethodChannel directly.
