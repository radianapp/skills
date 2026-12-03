---
type: llm
focus: trace
weight: 1
---

the view uses render_component (imported from django_cotton) wrapped in HttpResponse, maps the component name correctly (dots for folders, hyphens for underscores in filenames), and returns status 422 for an invalid form.
