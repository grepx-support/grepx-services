# Copyright (c) 2026 GrepX Private Limited (grepx.sg). All rights reserved.
# This file is part of the GrepX platform and is proprietary and confidential.
# Unauthorised copying, use, modification or distribution is strictly prohibited.

"""CHANGE_STATUS — move a task across the board (todo / in_progress / blocked / done), with an optional note."""
from grepx_service import RequestContext

from domain import can_edit
from dto import ReasonCode, TaskField as F, TaskState
from .common import load, save


def handle(ctx: RequestContext) -> None:
    task = load(ctx)
    if task is None:
        return ctx.reject(ReasonCode.UNKNOWN_TASK)
    state = ctx.text(F.STATE)
    if state not in {s.value for s in TaskState}:
        return ctx.reject(ReasonCode.INVALID_STATE)
    if not can_edit(task, ctx.text(F.ACTOR_ID), bool(ctx.get(F.ACTOR_IS_MANAGER, False))):
        return ctx.reject(ReasonCode.NOT_ALLOWED)
    previous, task[F.STATE.value] = task.get(F.STATE.value), state
    note = (ctx.text("note") or "")[:2000]
    save(ctx, task, "status", f"{previous} -> {state}" + (f": {note}" if note else ""))
