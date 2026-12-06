"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

from datetime import date


def _normalize_vendor(vendor: str) -> str:
    """Normalize a vendor name: strip, collapse whitespace, lowercase."""
    return " ".join(vendor.split()).lower()


def decide_claim(claim: dict, rules: dict, earlier_claims: list[dict], today: date) -> dict:
    """Decide one confirmed claim with three rules.

    claim: employee_id, grade (a text such as "3", or "" if unknown), vendor,
           expense_date (YYYY-MM-DD), amount (rupees, a number).
    rules: {"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}
    earlier_claims: this employee's claims already on file, each with vendor and expense_date.
    today: the course's business date.

    The three rules, in this order:
    - FIN-001 meal limit: amount at or under the limit for the employee's grade passes.
    - FIN-003 deadline: an expense at most max_age_days old passes (30 days passes, 31 fails).
    - FIN-008 duplicate: refused if an earlier claim has the same vendor and date. Vendors match
      ignoring capitals and extra spaces ("Cafe  Aroma" is "CAFE AROMA"). Build a set of
      (vendor, date) pairs from earlier_claims, so each check is one lookup.

    Return {"decision": ..., "decided_by": ..., "checks": [...]}:
    - "refused" with decided_by "FIN-008" if a duplicate, else "FIN-003" if past the deadline;
    - "approved" with decided_by "AUTO-001" only if all three rules pass;
    - otherwise "manager_review" with decided_by "" (for example over the meal limit, or no
      limit known for the grade): anything not clearly fine goes to a person, never to approval.
    Each check is {"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}.
    """
    # Build set of earlier (vendor, date) pairs for duplicate detection
    earlier_set = {(_normalize_vendor(ec["vendor"]), ec["expense_date"]) for ec in earlier_claims}
    
    # Parse the expense date
    expense_date = date.fromisoformat(claim["expense_date"])
    
    # Initialize checks
    checks = [
        {"rule_id": "FIN-001", "name": "Meal limit", "checked": "", "passed": False},
        {"rule_id": "FIN-003", "name": "Deadline", "checked": "", "passed": False},
        {"rule_id": "FIN-008", "name": "Duplicate", "checked": "", "passed": False},
    ]
    
    # FIN-001: Meal limit check
    grade = claim["grade"]
    amount = claim["amount"]
    limit = rules["meal_limit"].get(grade)
    
    if limit is None:
        checks[0]["checked"] = f"grade {grade!r} has no limit in the rule card"
        checks[0]["passed"] = False
    else:
        checks[0]["checked"] = f"₹{amount:,.2f} against limit of ₹{limit:,.2f} for grade {grade}"
        checks[0]["passed"] = amount <= limit
    
    # FIN-003: Deadline check
    age_days = (today - expense_date).days
    max_age = rules["max_age_days"]
    checks[1]["checked"] = f"{age_days} days old, limit is {max_age} days"
    checks[1]["passed"] = age_days <= max_age
    
    # FIN-008: Duplicate check
    normalized_vendor = _normalize_vendor(claim["vendor"])
    is_duplicate = (normalized_vendor, claim["expense_date"]) in earlier_set
    checks[2]["checked"] = f"vendor {claim['vendor']!r} on {claim['expense_date']}"
    checks[2]["passed"] = not is_duplicate
    
    # Determine decision
    if not checks[2]["passed"]:  # FIN-008 duplicate
        return {"decision": "refused", "decided_by": "FIN-008", "checks": checks}
    elif not checks[1]["passed"]:  # FIN-003 deadline
        return {"decision": "refused", "decided_by": "FIN-003", "checks": checks}
    elif not checks[0]["passed"]:  # FIN-001 meal limit
        return {"decision": "manager_review", "decided_by": "", "checks": checks}
    else:  # All passed
        return {"decision": "approved", "decided_by": "AUTO-001", "checks": checks}
