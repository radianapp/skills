---
type: llm
focus: trace
weight: 1
---

Success feedback after deletion uses DasaUI.toast with a plain message string (optionally a numeric duration as second argument), directly or via an HX-Trigger event handled with DasaUI.toast. It does not pass an options object such as { type: "success" } and does not build its own toast container.
