# Copyright (c) 2026 GrepX Private Limited (grepx.sg). All rights reserved.
# This file is part of the GrepX platform and is proprietary and confidential.
# Unauthorised copying, use, modification or distribution is strictly prohibited.

"""Action routing for task-service: one module per action."""
from grepx_service import ActionDispatcher

from dto import TaskAction
from . import create
from . import update
from . import change_status
from . import claim
from . import delete
from . import comment

TABLE = "task_requests"
ROUTES = {
    TaskAction.CREATE: create.handle,
    TaskAction.UPDATE: update.handle,
    TaskAction.CHANGE_STATUS: change_status.handle,
    TaskAction.CLAIM: claim.handle,
    TaskAction.DELETE: delete.handle,
    TaskAction.COMMENT: comment.handle,
}
handle = ActionDispatcher(ROUTES, TaskAction, TABLE)
