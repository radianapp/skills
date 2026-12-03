---
type: llm
focus: trace
weight: 1
---

The schema for the dataset detail GET and the create POST describes the envelope that success_response actually returns (success, message, data containing the dataset, errors, meta), through a helper such as envelope(DatasetSerializer) or an equivalent component, instead of the bare DatasetSerializer; the list keeps the pagination envelope.
