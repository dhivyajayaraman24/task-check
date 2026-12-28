from __future__ import annotations

from collections.abc import Iterable

from fastapi import HTTPException, status

from app.auth.session import AccountContext, MemberContext, StaffContext

STAFF_ROLE_ACTIONS: dict[str, frozenset[str]] = {
    "front_desk": frozenset({"member:lookup", "attendance:create"}),
    "branch_manager": frozenset(
        {"member:lookup", "attendance:create", "membership:manage", "classes:manage"}
    ),
    "central_management": frozenset({"*"}),
}


def require_member(context: AccountContext) -> MemberContext:
    if context.account_type != "member" or context.member is None:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Member access required.")
    return context.member


def require_staff(
    context: AccountContext,
    *,
    action: str,
    branch_id: str | None = None,
    allowed_roles: Iterable[str] | None = None,
) -> StaffContext:
    if context.account_type != "staff" or context.staff is None:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Staff access required.")
    if not context.staff.mfa_verified:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Staff MFA is required.")
    if allowed_roles is not None and context.staff.role not in set(allowed_roles):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Staff role is not allowed.",
        )

    allowed_actions = STAFF_ROLE_ACTIONS.get(context.staff.role, frozenset())
    if "*" not in allowed_actions and action not in allowed_actions:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Action is not allowed.")
    if (
        branch_id is not None
        and context.staff.role != "central_management"
        and branch_id not in context.staff.branch_ids
    ):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Branch is not assigned.")
    return context.staff
