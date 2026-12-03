from django.db import transaction
from django.core.exceptions import ValidationError

from reports.models import FaultReport
from assignments.models import Assignment
from workflow.models import StatusHistory


REPORT_TRANSITIONS = {
    "Submitted": ["Verified", "Rejected"],
    "Verified": ["Forwarded", "Needs More Info", "Rejected"],
    "Forwarded": ["Assigned", "Verified"],
    "Assigned": ["In Progress", "Verified"],
    "Needs More Info": ["Verified"],
    "In Progress": ["Resolved"],
    "Resolved": [],
    "Rejected": [],
}


def change_report_status(report, new_status, user, comment=""):
    old_status = report.status

    allowed = REPORT_TRANSITIONS.get(old_status, [])

    if new_status not in allowed:
        raise ValidationError(
            f"Cannot change report status from {old_status} "
            f"to {new_status}."
        )

    report.status = new_status
    report.save(update_fields=["status", "updated_at"])

    StatusHistory.objects.create(
        report=report,
        old_status=old_status,
        new_status=new_status,
        changed_by=user,
        comment=comment
    )


def check_admin2_technician(technician):
    if not technician.is_active:
        raise ValidationError("This technician account is inactive.")

    if technician.role != "ADMIN_2":
        raise ValidationError("Selected user is not an Admin 2 technician.")


@transaction.atomic
def assign_report(report_id, admin1, technician, priority, comment=""):
    report = FaultReport.objects.select_for_update().get(
        pk=report_id
    )

    if admin1.role != "ADMIN_1":
        raise ValidationError("Only Admin 1 can assign reports.")

    if report.status != "Verified":
        raise ValidationError(
            "Only Verified reports can be assigned."
        )

    check_admin2_technician(technician)

    if priority not in ["LOW", "MEDIUM", "HIGH", "URGENT"]:
        raise ValidationError("Invalid priority.")

    # Speciality matching
    category_specialty = {
        "water": "PLUMBER",
        "electricity": "ELECTRICIAN",
        "carpentry": "CARPENTER",
    }

    required_specialty = category_specialty.get(report.category)

    if required_specialty:
        if technician.specialty != required_specialty:
            raise ValidationError(
                f"This report requires a {required_specialty} technician."
            )

    # Prevent duplicate active assignments
    active_assignment = Assignment.objects.filter(
        report=report,
        status__in=[
            Assignment.Status.ASSIGNED,
            Assignment.Status.ACCEPTED,
            Assignment.Status.IN_PROGRESS,
            Assignment.Status.BLOCKED,
        ]
    ).exists()

    if active_assignment:
        raise ValidationError(
            "This report already has an active assignment."
        )

    report.priority = priority
    report.save(update_fields=["priority"])

    assignment = Assignment.objects.create(
        report=report,
        assigned_to=technician,
        assigned_by=admin1,
        status=Assignment.Status.ASSIGNED,
        comment=comment
    )

    change_report_status(
        report,
        "Forwarded",
        admin1,
        "Report assigned to Admin 2 technician."
    )

    return assignment


@transaction.atomic
def change_assignment_status(
    assignment_id,
    technician,
    new_status,
    comment=""
):
    assignment = Assignment.objects.select_for_update().get(
        pk=assignment_id
    )

    if assignment.assigned_to_id != technician.id:
        raise ValidationError(
            "You are not the technician assigned to this task."
        )

    if technician.role != "ADMIN_2":
        raise ValidationError("Only Admin 2 can update this task.")

    allowed_statuses = [
        Assignment.Status.ACCEPTED,
        Assignment.Status.DECLINED,
        Assignment.Status.IN_PROGRESS,
        Assignment.Status.BLOCKED,
        Assignment.Status.RESOLVED,
    ]

    if new_status not in allowed_statuses:
        raise ValidationError("Invalid assignment status.")

    if (
        new_status in [
            Assignment.Status.DECLINED,
            Assignment.Status.BLOCKED,
        ]
        and not comment.strip()
    ):
        raise ValidationError(
            "A comment is required when declining or blocking an assignment."
        )

    if assignment.status in [
        Assignment.Status.DECLINED,
        Assignment.Status.RESOLVED,
    ]:
        raise ValidationError("This assignment is already closed.")

    old_assignment_status = assignment.status

    if new_status == Assignment.Status.ACCEPTED:
        if old_assignment_status != Assignment.Status.ASSIGNED:
            raise ValidationError("Only assigned tasks can be accepted.")

        assignment.status = new_status

        if assignment.report.status == "Forwarded":
            change_report_status(
                assignment.report,
                "Assigned",
                technician,
                comment or "Technician accepted the task."
            )

    elif new_status == Assignment.Status.DECLINED:
        if old_assignment_status != Assignment.Status.ASSIGNED:
            raise ValidationError("Only assigned tasks can be declined.")

        assignment.status = new_status

        if assignment.report.status == "Forwarded":
            change_report_status(
                assignment.report,
                "Verified",
                technician,
                comment or "Technician declined the task."
            )

    elif new_status == Assignment.Status.IN_PROGRESS:
        if old_assignment_status not in [
            Assignment.Status.ACCEPTED,
            Assignment.Status.BLOCKED,
        ]:
            raise ValidationError(
                "Task must be accepted before starting."
            )

        assignment.status = new_status

        if assignment.report.status == "Assigned":
            change_report_status(
                assignment.report,
                "In Progress",
                technician,
                comment or "Work started."
            )

    elif new_status == Assignment.Status.BLOCKED:
        if old_assignment_status not in [
            Assignment.Status.ACCEPTED,
            Assignment.Status.IN_PROGRESS,
        ]:
            raise ValidationError(
                "Only accepted or in-progress tasks can be blocked."
            )

        assignment.status = new_status

    elif new_status == Assignment.Status.RESOLVED:
        if old_assignment_status != Assignment.Status.IN_PROGRESS:
            raise ValidationError(
                "Only in-progress tasks can be marked resolved."
            )

        assignment.status = new_status

        # Admin 2 finishes the task.
        # Admin 1 still has to confirm the report.

    assignment.comment = comment or assignment.comment

    assignment.save()

    return assignment


@transaction.atomic
def confirm_resolution(report_id, admin1, comment=""):
    report = FaultReport.objects.select_for_update().get(
        pk=report_id
    )

    if admin1.role != "ADMIN_1":
        raise ValidationError(
            "Only Admin 1 can confirm resolution."
        )

    if report.status != "In Progress":
        raise ValidationError(
            "Report must be In Progress before confirmation."
        )

    resolved_assignment = Assignment.objects.filter(
        report=report,
        status=Assignment.Status.RESOLVED
    ).exists()

    if not resolved_assignment:
        raise ValidationError(
            "Technician has not marked the task as resolved."
        )

    change_report_status(
        report,
        "Resolved",
        admin1,
        comment or "Admin 1 confirmed the resolution."
    )

    return report