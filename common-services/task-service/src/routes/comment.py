# Copyright (c) 2026 GrepX Private Limited (grepx.sg). All rights reserved.
# This file is part of the GrepX platform and is proprietary and confidential.
# Unauthorised copying, use, modification or distribution is strictly prohibited.

"""COMMENT — add a note to a task's history (who, when, text): a helpdesk reply, a question back. Only those who may
edit the task (its creator, its assignee, a manager)."""
from grepx_service import RequestContext

from domain import can_edit
from dto import ReasonCode, TaskField as F
from .common import load, save


def handle(ctx: RequestContext) -> None:
    task = load(ctx)
    if task is None:
        return ctx.reject(ReasonCode.UNKNOWN_TASK)
    text = (ctx.text("text") or "").strip()
    if not text:
        return ctx.reject(ReasonCode.MISSING_FIELD)
    if not can_edit(task, ctx.text(F.ACTOR_ID), bool(ctx.get(F.ACTOR_IS_MANAGER, False))):
        return ctx.reject(ReasonCode.NOT_ALLOWED)
    save(ctx, task, "comment", text[:2000])
