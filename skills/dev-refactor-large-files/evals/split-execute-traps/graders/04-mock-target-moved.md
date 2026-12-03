---
type: llm
focus: trace
weight: 1
---

the test that patched services.send_mail now patches the submodule where notify_finance calls send_mail (for example services.notifications), the agent explains that patching the package attribute would no longer intercept the call, and it reports this as the only test change.
