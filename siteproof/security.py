"""Role rights live in one table so they are easy to read, review and test."""
PERMISSIONS = {
    "contractor": {"view", "workitem.create", "evidence.submit", "change.submit"},
    "consultant": {"view", "evidence.submit", "change.review_consultant"},
    "owner":      {"view", "change.review_owner"},
}
def can(role, perm):
    return perm in PERMISSIONS.get(role, set())

class PermissionDenied(Exception): pass
class ValidationError(Exception): pass
