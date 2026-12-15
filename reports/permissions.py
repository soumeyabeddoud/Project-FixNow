
def is_admin(user):
    """Check if the user is an administrator."""
    return getattr(user, "role", None) in ["ADMIN_1", "ADMIN_2"]


def can_create_report(user):
    """Only students can create reports."""
    return getattr(user, "role", None) == "STUDENT"


def can_view_report(user, report):
    """Admins can view all reports; students only their own."""
    if is_admin(user):
        return True

    if getattr(user, "role", None) == "STUDENT":
        return report.student_id == user.id

    return False
