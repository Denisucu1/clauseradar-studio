"""Deterministic What-If Financial Simulator (100% exact Python arithmetic, zero LLM guessing).

Compares side-by-side:
1. What a scenario costs under the CURRENT contract (with its detected traps/penalties), vs.
2. What the exact same scenario costs under a FAIR renegotiated contract, plus a month-by-month curve.
"""
from __future__ import annotations

from typing import Any


def _compute_single_scenario(
    *,
    monthly_amount_eur: float,
    contract_months: int,
    deposit_eur: float,
    early_exit_penalty_eur: float,
    daily_late_penalty_pct: float,
    risk_categories: set[str],
    contract_type: str,
    exit_at_month: int,
    late_payment_days: int,
    missed_renewal_window: bool,
    unannounced_exit: bool,
) -> dict[str, Any]:
    total_months = max(1, int(contract_months))
    exit_month = max(1, min(total_months, int(exit_at_month)))
    late_days = max(0, int(late_payment_days))
    leaving_early = exit_month < total_months

    breakdown: list[dict[str, Any]] = []
    current_extra_loss = 0.0
    fair_extra_loss = 0.0

    # 1. Early termination impact
    if leaving_early:
        remaining_months = total_months - exit_month
        if "deposit_forfeiture" in risk_categories and deposit_eur > 0:
            current_extra_loss += deposit_eur
            breakdown.append(
                {
                    "label": "Pierderea garanției la plecare anticipată",
                    "current_eur": round(deposit_eur, 2),
                    "fair_eur": 0.0,
                    "explanation": "Contractul actual permite reținerea integrală a garanției dacă pleci înainte de termen.",
                }
            )

        if early_exit_penalty_eur > 0:
            current_extra_loss += early_exit_penalty_eur
            breakdown.append(
                {
                    "label": "Amendă fixă de reziliere anticipată",
                    "current_eur": round(early_exit_penalty_eur, 2),
                    "fair_eur": 0.0,
                    "explanation": "Despăgubire fixă impusă chiar și atunci când anunți din timp.",
                }
            )

        if contract_type == "saas" and "hidden_auto_renewal" in risk_categories:
            locked_saas = remaining_months * monthly_amount_eur
            current_extra_loss += locked_saas
            breakdown.append(
                {
                    "label": f"Plata obligatorie a celor {remaining_months} luni rămase (SaaS lock-in)",
                    "current_eur": round(locked_saas, 2),
                    "fair_eur": 0.0,
                    "explanation": "Clauza obligă la achitarea tuturor lunilor neconsumate la anulare anticipată.",
                }
            )

        # Under a fair contract, only an unannounced sudden exit costs at most 1 month of notice
        if unannounced_exit:
            fair_notice_cost = monthly_amount_eur
            fair_extra_loss += fair_notice_cost
            if current_extra_loss < fair_notice_cost:
                current_extra_loss += fair_notice_cost
            breakdown.append(
                {
                    "label": "Costul preavizului standard de 30 zile (plecare de pe o zi pe alta)",
                    "current_eur": round(monthly_amount_eur if current_extra_loss == fair_notice_cost else 0.0, 2),
                    "fair_eur": round(fair_notice_cost, 2),
                    "explanation": "Într-un contract echitabil, dacă anunți cu 30 de zile înainte costul este 0 EUR; doar plecarea fără preaviz costă 1 lună.",
                }
            )

    # 2. Late payment penalty impact
    if late_days > 0:
        raw_late_fee = monthly_amount_eur * (daily_late_penalty_pct / 100.0) * late_days
        # Fair contract: 5 grace days, 0.05%/day, capped at 10% of the monthly invoice
        billable_fair_days = max(0, late_days - 5)
        fair_late_fee = min(monthly_amount_eur * 0.10, monthly_amount_eur * 0.0005 * billable_fair_days)

        current_extra_loss += raw_late_fee
        fair_extra_loss += fair_late_fee
        breakdown.append(
            {
                "label": f"Penalități pentru {late_days} zile întârziere la plată ({daily_late_penalty_pct}%/zi)",
                "current_eur": round(raw_late_fee, 2),
                "fair_eur": round(fair_late_fee, 2),
                "explanation": "Contractul echitabil oferă 5 zile de grație, 0.05%/zi și plafon maxim de 10% din factură.",
            }
        )

    # 3. Missed narrow auto-renewal cancellation window (e.g., forgot to cancel 90 days ahead)
    if missed_renewal_window and (
        "hidden_auto_renewal" in risk_categories or "unilateral_price_or_data_lock" in risk_categories
    ):
        hike_multiplier = 1.20 if "unilateral_price_or_data_lock" in risk_categories else 1.0
        # Extra 3 months trapped while trying to exit + price hike over 12 months
        renewal_shock = (monthly_amount_eur * hike_multiplier * 3.0) + (
            monthly_amount_eur * (hike_multiplier - 1.0) * 9.0
        )
        current_extra_loss += renewal_shock
        breakdown.append(
            {
                "label": "Captivitate prin reînnoire tacită + majorare unilaterală tarif",
                "current_eur": round(renewal_shock, 2),
                "fair_eur": 0.0,
                "explanation": "Pierderea fereastrei de 60-90 zile prelungește forțat contractul la tarif majorat.",
            }
        )

    savings = max(0.0, current_extra_loss - fair_extra_loss)
    return {
        "current_extra_loss_eur": round(current_extra_loss, 2),
        "fair_extra_loss_eur": round(fair_extra_loss, 2),
        "money_saved_by_renegotiating_eur": round(savings, 2),
        "breakdown": breakdown,
    }


def run_what_if_simulation(
    *,
    financial_terms: dict[str, Any],
    risk_categories: list[str],
    contract_type: str = "general",
    exit_at_month: int = 6,
    late_payment_days: int = 0,
    missed_renewal_window: bool = False,
    unannounced_exit: bool = False,
) -> dict[str, Any]:
    """Compute exact financial exposure for the chosen sliders plus a full month-by-month exit chart."""
    monthly = float(financial_terms.get("monthly_amount_eur") or 500.0)
    total_months = max(1, int(financial_terms.get("contract_months") or 12))
    deposit = float(financial_terms.get("deposit_eur") or 0.0)
    exit_penalty = float(financial_terms.get("early_exit_penalty_eur") or 0.0)
    daily_pct = float(financial_terms.get("daily_late_penalty_pct") or 0.1)
    cat_set = set(risk_categories)

    scenario = _compute_single_scenario(
        monthly_amount_eur=monthly,
        contract_months=total_months,
        deposit_eur=deposit,
        early_exit_penalty_eur=exit_penalty,
        daily_late_penalty_pct=daily_pct,
        risk_categories=cat_set,
        contract_type=contract_type,
        exit_at_month=exit_at_month,
        late_payment_days=late_payment_days,
        missed_renewal_window=missed_renewal_window,
        unannounced_exit=unannounced_exit,
    )

    # Month-by-month curve so the frontend can draw a live chart from Month 1 .. Month N
    timeline_curve: list[dict[str, Any]] = []
    for month in range(1, total_months + 1):
        point = _compute_single_scenario(
            monthly_amount_eur=monthly,
            contract_months=total_months,
            deposit_eur=deposit,
            early_exit_penalty_eur=exit_penalty,
            daily_late_penalty_pct=daily_pct,
            risk_categories=cat_set,
            contract_type=contract_type,
            exit_at_month=month,
            late_payment_days=late_payment_days,
            missed_renewal_window=missed_renewal_window if month == total_months else False,
            unannounced_exit=unannounced_exit,
        )
        timeline_curve.append(
            {
                "month": month,
                "current_loss_eur": point["current_extra_loss_eur"],
                "fair_loss_eur": point["fair_extra_loss_eur"],
            }
        )

    return {
        "inputs": {
            "monthly_amount_eur": monthly,
            "contract_months": total_months,
            "exit_at_month": max(1, min(total_months, int(exit_at_month))),
            "late_payment_days": max(0, int(late_payment_days)),
            "missed_renewal_window": missed_renewal_window,
            "unannounced_exit": unannounced_exit,
        },
        **scenario,
        "timeline_curve": timeline_curve,
    }
