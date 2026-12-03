---
type: llm
focus: trace
weight: 1
---

The updated document describes the new route leave/<int:pk>/decide/ handled by leave_decide in leave/views.py (login required, POST only), decide_leave in leave/services.py with the permission leave.approve_leaverequest and the rule that only pending requests can be decided, the approver field and the Status choices pending, approved and rejected on LeaveRequest, and the overlap check in submit_leave that ignores rejected requests.
