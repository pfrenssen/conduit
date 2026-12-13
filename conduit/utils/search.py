from typing import Any


def build_search_constraints(
    constraints: dict[str, Any] | None = None,
    **kwargs,
) -> dict[str, Any]:
    """
    Build standardized search constraints from various inputs.

    Args:
        constraints: Base constraints dictionary
        **kwargs: Additional constraint parameters

    Returns:
        Combined constraints dictionary
    """
    if constraints is None:
        constraints = {}

    # Add any additional constraints from kwargs
    constraints.update(kwargs)

    return constraints


def build_user_search_constraints(
    ids: list[int] | None = None,
    phids: list[str] | None = None,
    usernames: list[str] | None = None,
    name_like: str | None = None,
    is_admin: bool | None = None,
    is_disabled: bool | None = None,
    is_bot: bool | None = None,
    is_mailing_list: bool | None = None,
    needs_approval: bool | None = None,
    mfa: bool | None = None,
    created_start: int | None = None,
    created_end: int | None = None,
    fulltext_query: str | None = None,
    **kwargs,
) -> dict[str, Any]:
    """
    Build user-specific search constraints.

    Args:
        ids: List of user IDs
        phids: List of user PHIDs
        usernames: List of usernames
        name_like: Filter by name containing this string
        is_admin: Filter by admin status
        is_disabled: Filter by disabled status
        is_bot: Filter by bot status
        is_mailing_list: Filter by mailing list status
        needs_approval: Filter by approval status
        mfa: Filter by MFA enrollment
        created_start: Created after this timestamp
        created_end: Created before this timestamp
        fulltext_query: Full-text search query
        **kwargs: Additional constraints

    Returns:
        User search constraints dictionary
    """
    constraints = {}

    if ids:
        constraints["ids"] = ids
    if phids:
        constraints["phids"] = phids
    if usernames:
        constraints["usernames"] = usernames
    if name_like:
        constraints["nameLike"] = name_like
    if is_admin is not None:
        constraints["isAdmin"] = is_admin
    if is_disabled is not None:
        constraints["isDisabled"] = is_disabled
    if is_bot is not None:
        constraints["isBot"] = is_bot
    if is_mailing_list is not None:
        constraints["isMailingList"] = is_mailing_list
    if needs_approval is not None:
        constraints["needsApproval"] = needs_approval
    if mfa is not None:
        constraints["mfa"] = mfa
    if created_start is not None:
        constraints["createdStart"] = created_start
    if created_end is not None:
        constraints["createdEnd"] = created_end
    if fulltext_query:
        constraints["query"] = fulltext_query

    # Add any additional constraints
    constraints.update(kwargs)

    return constraints


def build_task_search_constraints(
    assigned: list[str] | None = None,
    author_phids: list[str] | None = None,
    statuses: list[str] | None = None,
    priorities: list[int] | None = None,
    projects: list[str] | None = None,
    subscribers: list[str] | None = None,
    fulltext_query: str | None = None,
    has_parents: bool | None = None,
    has_subtasks: bool | None = None,
    created_after: int | None = None,
    created_before: int | None = None,
    modified_after: int | None = None,
    modified_before: int | None = None,
    **kwargs,
) -> dict[str, Any]:
    """
    Build task-specific search constraints.

    Args:
        assigned: List of assignees
        author_phids: List of author PHIDs
        statuses: List of statuses
        priorities: List of priorities
        projects: List of projects
        subscribers: List of subscribers
        fulltext_query: Full-text search query
        has_parents: Filter by parent tasks
        has_subtasks: Filter by subtasks
        created_after: Created after this timestamp
        created_before: Created before this timestamp
        modified_after: Modified after this timestamp
        modified_before: Modified before this timestamp
        **kwargs: Additional constraints

    Returns:
        Task search constraints dictionary
    """
    constraints = {}

    if assigned:
        constraints["assigned"] = assigned
    if author_phids:
        constraints["authorPHIDs"] = author_phids
    if statuses:
        constraints["statuses"] = statuses
    if priorities:
        constraints["priorities"] = priorities
    if projects:
        constraints["projects"] = projects
    if subscribers:
        constraints["subscribers"] = subscribers
    if fulltext_query:
        constraints["query"] = fulltext_query
    if has_parents is not None:
        constraints["hasParents"] = has_parents
    if has_subtasks is not None:
        constraints["hasSubtasks"] = has_subtasks
    if created_after:
        constraints["createdStart"] = created_after
    if created_before:
        constraints["createdEnd"] = created_before
    if modified_after:
        constraints["modifiedStart"] = modified_after
    if modified_before:
        constraints["modifiedEnd"] = modified_before

    # Add any additional constraints
    constraints.update(kwargs)

    return constraints


def build_repository_search_constraints(
    name_contains: str | None = None,
    vcs_type: str | None = None,
    status: str | None = None,
    callsigns: list[str] | None = None,
    names: list[str] | None = None,
    short_names: list[str] | None = None,
    **kwargs,
) -> dict[str, Any]:
    """
    Build repository-specific search constraints.

    Args:
        name_contains: Filter by name containing this string
        vcs_type: Filter by VCS type
        status: Filter by status
        callsigns: List of callsigns
        names: List of names
        short_names: List of short names
        **kwargs: Additional constraints

    Returns:
        Repository search constraints dictionary
    """
    constraints = {}

    if name_contains:
        constraints["name"] = name_contains
    if vcs_type:
        constraints["vcs"] = vcs_type
    if status:
        constraints["status"] = status
    if callsigns:
        constraints["callsigns"] = callsigns
    if names:
        constraints["names"] = names
    if short_names:
        constraints["shortNames"] = short_names

    # Add any additional constraints
    constraints.update(kwargs)

    return constraints
