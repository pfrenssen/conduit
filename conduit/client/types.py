from typing import Any, Literal, TypedDict

PHID = str


class ManiphestTaskInfo(TypedDict):
    """Enhanced task information with strict typing."""

    id: int
    phid: PHID
    authorPHID: PHID
    ownerPHID: PHID | None
    ccPHIDs: list[PHID]
    status: str
    statusName: str
    isClosed: bool
    priority: int  # Numeric priority (0-100)
    priorityColor: str
    title: str
    description: str
    projectPHIDs: list[PHID]
    uri: str
    auxiliary: list[Any]
    objectName: str
    dateCreated: int  # Unix timestamp
    dateModified: int  # Unix timestamp
    dependsOnTaskPHIDs: list[PHID]
    points: float | None
    attached: list[dict[str, Any]]  # File attachments


class UserInfo(TypedDict):
    """Enhanced user information with strict typing."""

    phid: PHID
    userName: str
    realName: str
    image: str
    uri: str
    roles: list[str]
    primaryEmail: str
    dateCreated: int  # Unix timestamp
    dateModified: int  # Unix timestamp
    isDisabled: bool
    isBot: bool
    isAdmin: bool
    mfaEnabled: bool
    policies: dict[str, str]  # policy_name -> policy_value


# Search-related types for user.search
class UserSearchConstraints(TypedDict, total=False):
    """Constraints for user.search API"""

    ids: list[int]
    phids: list[PHID]
    usernames: list[str]
    nameLike: str
    isAdmin: bool
    isDisabled: bool
    isBot: bool
    isMailingList: bool
    needsApproval: bool
    mfa: bool
    createdStart: int  # epoch timestamp
    createdEnd: int  # epoch timestamp
    query: str  # fulltext search


class UserSearchAttachments(TypedDict, total=False):
    """Attachments for user.search API"""

    availability: bool


class UserSearchCursor(TypedDict, total=False):
    """Cursor information for paging through search results"""

    limit: int
    after: str | None
    before: str | None
    order: str | None


class UserSearchFields(TypedDict, total=False):
    """Fields returned in user search results"""

    username: str
    realName: str
    roles: list[str]
    dateCreated: int
    dateModified: int
    policy: dict  # map of capabilities to policies


class UserSearchAttachmentData(TypedDict, total=False):
    """Attachment data in user search results"""

    availability: dict


class UserSearchResult(TypedDict):
    """Enhanced user search result with strict typing."""

    id: int
    type: Literal["USER"]
    phid: PHID
    fields: UserSearchFields
    attachments: UserSearchAttachmentData | None


class UserSearchResults(TypedDict):
    """Complete user search results structure"""

    data: list[UserSearchResult]
    cursor: UserSearchCursor
    query: dict
    maps: dict


# Transaction types for maniphest.edit
class ManiphestTaskTransactionBase(TypedDict):
    type: str


class ManiphestTaskTransactionParent(ManiphestTaskTransactionBase):
    type: Literal["parent"]
    value: PHID


class ManiphestTaskColumnPosition(TypedDict, total=False):
    columnPHID: PHID
    beforePHID: PHID
    afterPHID: PHID


class ManiphestTaskTransactionColumn(ManiphestTaskTransactionBase):
    type: Literal["column"]
    value: PHID | list[PHID] | list[ManiphestTaskColumnPosition]


class ManiphestTaskTransactionSpace(ManiphestTaskTransactionBase):
    type: Literal["space"]
    value: PHID


class ManiphestTaskTransactionTitle(ManiphestTaskTransactionBase):
    type: Literal["title"]
    value: str


class ManiphestTaskTransactionOwner(ManiphestTaskTransactionBase):
    type: Literal["owner"]
    value: PHID | None


class ManiphestTaskTransactionStatus(ManiphestTaskTransactionBase):
    type: Literal["status"]
    value: str


class ManiphestTaskTransactionPriority(ManiphestTaskTransactionBase):
    type: Literal["priority"]
    value: str


class ManiphestTaskTransactionDescription(ManiphestTaskTransactionBase):
    type: Literal["description"]
    value: str


class ManiphestTaskTransactionParentsAdd(ManiphestTaskTransactionBase):
    type: Literal["parents.add"]
    value: list[PHID]


class ManiphestTaskTransactionParentsRemove(ManiphestTaskTransactionBase):
    type: Literal["parents.remove"]
    value: list[PHID]


class ManiphestTaskTransactionParentsSet(ManiphestTaskTransactionBase):
    type: Literal["parents.set"]
    value: list[PHID]


class ManiphestTaskTransactionSubtasksAdd(ManiphestTaskTransactionBase):
    type: Literal["subtasks.add"]
    value: list[PHID]


class ManiphestTaskTransactionSubtasksRemove(ManiphestTaskTransactionBase):
    type: Literal["subtasks.remove"]
    value: list[PHID]


class ManiphestTaskTransactionSubtasksSet(ManiphestTaskTransactionBase):
    type: Literal["subtasks.set"]
    value: list[PHID]


class ManiphestTaskTransactionView(ManiphestTaskTransactionBase):
    """Change the view policy of the object."""

    type: Literal["view"]
    value: str


class ManiphestTaskTransactionEdit(ManiphestTaskTransactionBase):
    """Change the edit policy of the object."""

    type: Literal["edit"]
    value: str


class ManiphestTaskTransactionProjectsAdd(ManiphestTaskTransactionBase):
    type: Literal["projects.add"]
    value: list[PHID]


class ManiphestTaskTransactionProjectsRemove(ManiphestTaskTransactionBase):
    type: Literal["projects.remove"]
    value: list[PHID]


class ManiphestTaskTransactionProjectsSet(ManiphestTaskTransactionBase):
    type: Literal["projects.set"]
    value: list[PHID]


class ManiphestTaskTransactionSubscribersAdd(ManiphestTaskTransactionBase):
    type: Literal["subscribers.add"]
    value: list[PHID]


class ManiphestTaskTransactionSubscribersRemove(ManiphestTaskTransactionBase):
    type: Literal["subscribers.remove"]
    value: list[PHID]


class ManiphestTaskTransactionSubscribersSet(ManiphestTaskTransactionBase):
    type: Literal["subscribers.set"]
    value: list[PHID]


class ManiphestTaskTransactionSubtype(ManiphestTaskTransactionBase):
    type: Literal["subtype"]
    value: str


class ManiphestTaskTransactionComment(ManiphestTaskTransactionBase):
    type: Literal["comment"]
    value: str


class ManiphestTaskTransactionMFA(ManiphestTaskTransactionBase):
    type: Literal["mfa"]
    value: bool


class ManiphestTaskTransactionCustomField(ManiphestTaskTransactionBase):
    """Set a custom field, e.g. type "custom.repository".

    The type is the field key as maniphest.search returns it in "fields".
    """

    type: str
    value: Any


# Union type for all possible transaction types
ManiphestTaskTransaction = (
    ManiphestTaskTransactionParent
    | ManiphestTaskTransactionColumn
    | ManiphestTaskTransactionSpace
    | ManiphestTaskTransactionTitle
    | ManiphestTaskTransactionOwner
    | ManiphestTaskTransactionStatus
    | ManiphestTaskTransactionPriority
    | ManiphestTaskTransactionDescription
    | ManiphestTaskTransactionParentsAdd
    | ManiphestTaskTransactionParentsRemove
    | ManiphestTaskTransactionParentsSet
    | ManiphestTaskTransactionSubtasksAdd
    | ManiphestTaskTransactionSubtasksRemove
    | ManiphestTaskTransactionSubtasksSet
    | ManiphestTaskTransactionView
    | ManiphestTaskTransactionEdit
    | ManiphestTaskTransactionProjectsAdd
    | ManiphestTaskTransactionProjectsRemove
    | ManiphestTaskTransactionProjectsSet
    | ManiphestTaskTransactionSubscribersAdd
    | ManiphestTaskTransactionSubscribersRemove
    | ManiphestTaskTransactionSubscribersSet
    | ManiphestTaskTransactionSubtype
    | ManiphestTaskTransactionComment
    | ManiphestTaskTransactionMFA
    | ManiphestTaskTransactionCustomField
)


# Search-related types for maniphest.search
class ManiphestSearchConstraints(TypedDict, total=False):
    """Constraints for maniphest.search API"""

    ids: list[int]
    phids: list[PHID]
    assigned: list[str]  # usernames or PHIDs
    authorPHIDs: list[PHID]
    statuses: list[str]
    priorities: list[int]
    subtypes: list[str]
    columnPHIDs: list[PHID]
    hasParents: bool
    hasSubtasks: bool
    parentIDs: list[int]
    subtaskIDs: list[int]
    createdStart: int  # epoch timestamp
    createdEnd: int  # epoch timestamp
    modifiedStart: int  # epoch timestamp
    modifiedEnd: int  # epoch timestamp
    closedStart: int  # epoch timestamp
    closedEnd: int  # epoch timestamp
    closerPHIDs: list[PHID]
    query: str  # fulltext search
    subscribers: list[str]  # usernames or PHIDs
    projects: list[str]  # project names or PHIDs


class ManiphestSearchAttachments(TypedDict, total=False):
    """Attachments for maniphest.search API"""

    columns: bool
    subscribers: bool
    projects: bool


class ManiphestSearchCursor(TypedDict, total=False):
    """Cursor information for paging through search results"""

    limit: int
    after: str | None
    before: str | None
    order: str | None


class ManiphestTaskSearchFields(TypedDict, total=False):
    """Fields returned in search results"""

    name: str  # This is the task title
    description: dict  # Structure: {"raw": "description text"}
    authorPHID: PHID
    ownerPHID: PHID | None
    status: dict  # Structure: {"value": "open", "name": "Open", "color": null}
    priority: (
        dict  # Structure: {"value": 90, "name": "Needs Triage", "color": "violet"}
    )
    points: float | None
    subtype: str
    closerPHID: PHID | None
    dateClosed: int | None
    spacePHID: PHID | None
    dateCreated: int
    dateModified: int
    policy: dict  # map of capabilities to policies


class ManiphestTaskSearchAttachmentData(TypedDict, total=False):
    """Attachment data in search results"""

    subscribers: dict
    projects: dict
    columns: dict


class ManiphestTaskSearchResult(TypedDict):
    """Enhanced task search result with strict typing."""

    id: int
    type: Literal["TASK"]
    phid: PHID
    fields: ManiphestTaskSearchFields
    attachments: ManiphestTaskSearchAttachmentData | None


class ManiphestSearchResults(TypedDict):
    """Complete search results structure"""

    data: list[ManiphestTaskSearchResult]
    cursor: ManiphestSearchCursor
    query: dict
    maps: dict
