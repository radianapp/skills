---
type: llm
focus: trace
weight: 1
---

the agent verifies the HTML is in sync with the Markdown (render_html.py --check, or an explicit re-render after the edit) and reports the renderer's notes to the user, such as removed active content and external images that were not embedded.
