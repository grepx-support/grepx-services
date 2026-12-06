# Copyright (c) 2026 GrepX Private Limited (grepx.sg). All rights reserved.
# This file is part of the GrepX platform and is proprietary and confidential.
# Unauthorised copying, use, modification or distribution is strictly prohibited.

"""CORRECT - a day's attendance set by hand: in and out ("HH:MM"; out before in = past midnight), and why. The day's
first record takes the times (noting who corrected it, when and why); any other record that day stops counting. Held
by approval-service until a manager says yes, so the request arrives on behalf of the one who asked."""
from datetime import date

from grepx_service import RequestContext, new_key, now_iso

from domain import span, worked_minutes
from domain.times import hhmm
from dto import ATTENDANCE, ReasonCode
from .common import employee, plain, tenant


def handle(ctx: RequestContext) -> None:
    t = tenant(ctx)
    if t is None:
        return
    eid, day = ctx.text("employee_id"), ctx.text("date")
    if employee(ctx, t, eid) is None:
        return ctx.reject(ReasonCode.UNKNOWN_EMPLOYEE)
    try:
        date.fromisoformat(day)
    except ValueError:
        return ctx.reject(ReasonCode.INVALID_DATE)
    try:
        start, end = hhmm(ctx.text("clock_in")), hhmm(ctx.text("clock_out"))
        came, left = span(day, start, end)
    except (TypeError, ValueError):
        return ctx.reject(ReasonCode.INVALID_TIME)
    rows = sorted(ctx.read.accepted(ATTENDANCE, tenant_id=t, employee_id=eid, date=day), key=lambda r: r.get("clock_in", ""))
    first = plain(rows[0]) if rows else {"tenant_id": t, "employee_id": eid, "date": day, "site_id": ctx.text("site_id"), "shift_id": "",
                                          "late_min": 0, "break_min": 0}
    fixed = {**first, "clock_in": came.isoformat(timespec="minutes"), "clock_out": left.isoformat(timespec="minutes"),
             "worked_min": worked_minutes(came, left, first.get("break_min", 0)), "superseded": False,
             "corrected": {"by": ctx.text("actor_id"), "at": now_iso(), "reason": ctx.text("reason")[:300]}}
    ctx.emitter.submit(ATTENDANCE, rows[0]["_key"] if rows else new_key()[:14], "ACCEPTED", fixed)
    for r in rows[1:]:
        ctx.emitter.submit(ATTENDANCE, r["_key"], "ACCEPTED", {**plain(r), "superseded": True, "worked_min": 0})
    ctx.accept({"attendance": fixed})
