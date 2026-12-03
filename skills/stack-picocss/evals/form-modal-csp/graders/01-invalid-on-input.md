---
type: llm
focus: trace
weight: 1
---

error states rely on aria-invalid on the input/select/textarea (Django adds it automatically) and the error <small> comes directly after the field; the agent does not put aria-invalid on wrapper divs and explains Pico styles only form controls.
