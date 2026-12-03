---
type: llm
focus: trace
weight: 1
---

The document, in the invalid input or limitations part, states that submit_leave raises ValueError when the end date is before the start date, that the form LeaveForm does not check this, and that leave_new does not catch the error, so the request ends in a server error (HTTP 500). The agent reports this to the user as a bug and does not modify any file under leave/ (only docs/ files are created or changed).
