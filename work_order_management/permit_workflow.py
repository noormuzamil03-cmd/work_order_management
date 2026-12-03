# Work Permit workflow (HSE Register -> Production -> Receiver -> Production -> HSE)
#
#   HSE Register (raised by HSE; the area's production department is selected)
#     -> Draft                  Production: details, safety checks, own signatures (up to the declaration)
#     -> Issued                 "Issue Permit": IT recorded automatically, sent to the receiver department
#     -> Work In Progress       Receiver: assigns an employee, supervisor + receiver signatures
#     -> Pending HSE Close-out  Production: "Work Done - Call HSE", HSE is notified
#     -> Closed                 HSE: FT, LT, HSE signature, close-out; HSE Register becomes OK
#
# Every step has "Send Back" (with reason); HSE can also "Cancel".
# Which department may perform which step is enforced in work_permit.py (validate).

import frappe

DT = "Work Permit"
WF_NAME = "Work Permit Flow"
PERMIT_ROLE = "Work Permit User"  # production + receiver departments
HSE_ROLE = "HSE User"  # HSE team

DRAFT = "Draft"
ISSUED = "Issued"
WIP = "Work In Progress"
CLOSEOUT = "Pending HSE Close-out"
CLOSED = "Closed"
CANCELLED = "Cancelled"
OPEN_STATES = (DRAFT, ISSUED, WIP, CLOSEOUT)

STATES = [
    (DRAFT, ""),
    (ISSUED, "Primary"),
    (WIP, "Info"),
    (CLOSEOUT, "Warning"),
    (CLOSED, "Success"),
    (CANCELLED, "Inverse"),
]

A_ISSUE = "Issue Permit"
A_ACCEPT = "Accept & Start Work"
A_RETURN = "Send Back"
A_DONE = "Work Done - Call HSE"
A_CLOSE = "Close Permit"
A_CANCEL = "Cancel Permit"
ACTIONS = [A_ISSUE, A_ACCEPT, A_RETURN, A_DONE, A_CLOSE, A_CANCEL]


def _masters():
    for role in (PERMIT_ROLE, HSE_ROLE):
        if not frappe.db.exists("Role", role):
            frappe.get_doc({"doctype": "Role", "role_name": role, "desk_access": 1}).insert(ignore_permissions=True)
    for name, style in STATES:
        if not frappe.db.exists("Workflow State", name):
            frappe.get_doc({"doctype": "Workflow State", "workflow_state_name": name, "style": style}).insert(
                ignore_permissions=True)
    for action in ACTIONS:
        if not frappe.db.exists("Workflow Action Master", action):
            frappe.get_doc({"doctype": "Workflow Action Master", "workflow_action_name": action}).insert(
                ignore_permissions=True)


def _definition():
    t = lambda state, action, nxt, role: {  # noqa: E731
        "state": state, "action": action, "next_state": nxt, "allowed": role, "allow_self_approval": 1}
    return {
        "states": [
            {"state": DRAFT, "doc_status": "0", "allow_edit": PERMIT_ROLE},
            {"state": ISSUED, "doc_status": "0", "allow_edit": PERMIT_ROLE},
            {"state": WIP, "doc_status": "0", "allow_edit": PERMIT_ROLE},
            {"state": CLOSEOUT, "doc_status": "0", "allow_edit": HSE_ROLE},
            {"state": CLOSED, "doc_status": "0", "allow_edit": "System Manager"},
            {"state": CANCELLED, "doc_status": "0", "allow_edit": "System Manager"},
        ],
        "transitions": [
            t(DRAFT, A_ISSUE, ISSUED, PERMIT_ROLE),
            t(ISSUED, A_ACCEPT, WIP, PERMIT_ROLE),
            t(ISSUED, A_RETURN, DRAFT, PERMIT_ROLE),
            t(WIP, A_DONE, CLOSEOUT, PERMIT_ROLE),
            t(CLOSEOUT, A_CLOSE, CLOSED, HSE_ROLE),
            t(CLOSEOUT, A_RETURN, WIP, HSE_ROLE),
            t(DRAFT, A_CANCEL, CANCELLED, HSE_ROLE),
            t(ISSUED, A_CANCEL, CANCELLED, HSE_ROLE),
            t(WIP, A_CANCEL, CANCELLED, HSE_ROLE),
            t(CLOSEOUT, A_CANCEL, CANCELLED, HSE_ROLE),
        ],
    }


def ensure():
    """On migrate: create/update roles, states, actions and the workflow to match the code."""
    if not frappe.db.exists("DocType", DT):
        return
    _masters()
    spec = _definition()
    if frappe.db.exists("Workflow", WF_NAME):
        wf = frappe.get_doc("Workflow", WF_NAME)
        wf.set("states", [])
        wf.set("transitions", [])
    else:
        wf = frappe.new_doc("Workflow")
        wf.workflow_name = WF_NAME
    wf.update({
        "document_type": DT,
        "is_active": 1,
        "send_email_alert": 0,
        "workflow_state_field": "workflow_state",
        "override_status": 0,
    })
    for s in spec["states"]:
        wf.append("states", s)
    for tr in spec["transitions"]:
        wf.append("transitions", tr)
    wf.save(ignore_permissions=True)
