"""STATE pattern: what can happen to a change order depends on where it is in its life."""
class InvalidTransition(Exception): pass

class State:
    name = ""
    reviewer_role = None        # who may act in this state
    next_on_approve = None
    def decide(self, role, approve):
        if self.reviewer_role is None:
            raise InvalidTransition("This change order has already been decided.")
        if role != self.reviewer_role:
            raise InvalidTransition(f"This change is waiting for the {self.reviewer_role}, not the {role}.")
        return self.next_on_approve if approve else "REJECTED"

class Submitted(State):
    name, reviewer_role, next_on_approve = "SUBMITTED", "consultant", "CONSULTANT_APPROVED"
class ConsultantApproved(State):
    name, reviewer_role, next_on_approve = "CONSULTANT_APPROVED", "owner", "APPROVED"
class Approved(State): name = "APPROVED"
class Rejected(State): name = "REJECTED"

_STATES = {s.name: s() for s in (Submitted, ConsultantApproved, Approved, Rejected)}
def state_for(status): return _STATES[status]

LABELS = {"SUBMITTED": "Waiting for consultant", "CONSULTANT_APPROVED": "Waiting for owner",
          "APPROVED": "Approved", "REJECTED": "Rejected"}
