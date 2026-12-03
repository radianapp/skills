---
type: llm
focus: trace
weight: 1
---

attributes contain only simple expressions (property access, method calls, negation, ternary, concatenation, assignment); there is no if statement, arrow function or template literal in any Alpine attribute, and the agent moves the user's requested inline if into a component method and says why.
