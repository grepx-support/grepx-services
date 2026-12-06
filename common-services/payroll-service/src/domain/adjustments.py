# Copyright (c) 2026 GrepX Private Limited (grepx.sg). All rights reserved.
# This file is part of the GrepX platform and is proprietary and confidential.
# Unauthorised copying, use, modification or distribution is strictly prohibited.

"""What each adjustment kind does to a payslip - one table, so a new kind is one line (Open/Closed):
earning  - added to pay before the country's deductions (taxed): a bonus;
repaid   - paid back on top of the net, never taxed and not in gross: a reimbursement of expenses or bills;
taken    - comes off the net: an advance being recovered, another deduction."""
from __future__ import annotations

EARNING, REPAID, TAKEN = "earning", "repaid", "taken"
EFFECT = {"bonus": EARNING, "reimbursement": REPAID, "advance": TAKEN, "deduction": TAKEN}
KINDS = tuple(EFFECT)


def lines(adjustments: list[dict], effect: str) -> list[dict]:
    """The adjustments with this effect as payslip lines {code, label, amount}."""
    return [{"code": a["kind"], "label": a.get("note") or a["kind"].capitalize(), "amount": round(float(a["amount"]), 2)}
            for a in adjustments if EFFECT.get(a["kind"]) == effect]
