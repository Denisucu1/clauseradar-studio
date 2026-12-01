"""Semantic Diff Engine ("Anti-Șmecherii"): compares Version 1 vs Version 2 of a contract."""
from __future__ import annotations

import difflib
import re
from typing import Any

from app.services.pdf_parser import split_into_clauses, text_to_pages
from app.services.risk_engine import analyze_contract_clauses, extract_financial_terms

# Built-in v1 (fair promise) vs v2 (sneaky edits) demo pair for 1-click live presentations
DEMO_DIFF_PAIR = {
    "title": "Contract Închiriere: Varianta promisă (v1) vs. Varianta retrimisă pe email (v2)",
    "version_a_text": """--- PAGINA 1 ---
Art. 1. Chiria și durata
Durata închirierii este de 12 luni, cu o chirie lunară de 600 EUR pe lună.

Art. 2. Garanția
Chiriașul achită o garanție de 600 EUR, care se restituie integral la predarea apartamentului pe bază de proces-verbal.

Art. 3. Penalități de întârziere
În caz de întârziere la plată mai mare de 5 zile, se aplică penalități de 0.05% pe zi, plafonate la 10% din suma restantă.

Art. 4. Vizitarea apartamentului
Proprietarul poate vizita apartamentul doar cu acordul Chiriașului și cu notificare scrisă cu 48 de ore înainte.

Art. 5. Încetarea contractului
Oricare dintre părți poate înceta contractul cu un preaviz scris de 30 de zile, fără alte penalități.
""",
    "version_b_text": """--- PAGINA 1 ---
Art. 1. Chiria și durata
Durata închirierii este de 12 luni, cu o chirie lunară de 650 EUR pe lună.

Art. 2. Garanția
Chiriașul achită o garanție de 1300 EUR, pe care Proprietarul o poate reține integral garanția fără nicio justificare contabilă la final.

Art. 3. Penalități de întârziere
În caz de întârziere la plată mai mare de 2 zile, se aplică penalități de 2.5% pe zi din suma restantă, fără niciun plafon maxim.

Art. 4. Vizitarea apartamentului
Proprietarul poate intra în apartament oricând, în lipsa Chiriașului și fără notificare prealabilă.

Art. 5. Încetarea contractului
Proprietarul poate înceta unilateral contractul cu preaviz de 5 zile, iar Chiriașul plătește o despăgubire fixă de 1950 EUR dacă pleacă înainte de 12 luni.
""",
}

_RISK_RANK = {"safe": 0, "warning": 1, "critical": 2}


def _word_diff_tokens(old_text: str, new_text: str) -> tuple[list[str], list[str]]:
    old_words = re.findall(r"\S+", old_text)
    new_words = re.findall(r"\S+", new_text)
    matcher = difflib.SequenceMatcher(a=old_words, b=new_words)
    removed: list[str] = []
    added: list[str] = []
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag in ("replace", "delete"):
            removed.extend(old_words[i1:i2])
        if tag in ("replace", "insert"):
            added.extend(new_words[j1:j2])
    return removed[:25], added[:25]


def compare_contract_versions(version_a_text: str, version_b_text: str) -> dict[str, Any]:
    """Compare Version 1 and Version 2 clause-by-clause and measure legal & financial shift."""
    terms_a = extract_financial_terms(version_a_text)
    terms_b = extract_financial_terms(version_b_text)

    clauses_a, _, score_a, _ = analyze_contract_clauses(split_into_clauses(text_to_pages(version_a_text)), terms_a)
    clauses_b, _, score_b, _ = analyze_contract_clauses(split_into_clauses(text_to_pages(version_b_text)), terms_b)

    map_a = {c["clause_code"]: c for c in clauses_a}
    map_b = {c["clause_code"]: c for c in clauses_b}
    ordered_codes = list(dict.fromkeys([c["clause_code"] for c in clauses_a] + [c["clause_code"] for c in clauses_b]))

    changes: list[dict[str, Any]] = []
    sneaky_count = 0
    extra_exposure_eur = 0.0

    for code in ordered_codes:
        ca = map_a.get(code)
        cb = map_b.get(code)

        if ca is None and cb is not None:
            impact = "sneaky_trap" if cb["risk_level"] != "safe" else "neutral"
            if impact == "sneaky_trap":
                sneaky_count += 1
            extra_exposure_eur += cb["estimated_exposure_eur"]
            changes.append(
                {
                    "clause_code": code,
                    "title": cb["title"],
                    "change_type": "added",
                    "impact": impact,
                    "old_risk": "none",
                    "new_risk": cb["risk_level"],
                    "old_text": "",
                    "new_text": cb["original_text"],
                    "removed_words": [],
                    "added_words": re.findall(r"\S+", cb["original_text"])[:20],
                    "explanation": f"Clauză nouă adăugată în v2: {cb['plain_explanation']}",
                }
            )
        elif cb is None and ca is not None:
            changes.append(
                {
                    "clause_code": code,
                    "title": ca["title"],
                    "change_type": "removed",
                    "impact": "neutral",
                    "old_risk": ca["risk_level"],
                    "new_risk": "none",
                    "old_text": ca["original_text"],
                    "new_text": "",
                    "removed_words": re.findall(r"\S+", ca["original_text"])[:20],
                    "added_words": [],
                    "explanation": "Această clauză din v1 a fost ștearsă complet în v2.",
                }
            )
        elif ca is not None and cb is not None:
            if ca["original_text"].strip() == cb["original_text"].strip():
                continue

            removed_w, added_w = _word_diff_tokens(ca["original_text"], cb["original_text"])
            rank_before = _RISK_RANK.get(ca["risk_level"], 0)
            rank_after = _RISK_RANK.get(cb["risk_level"], 0)
            delta_exp = cb["estimated_exposure_eur"] - ca["estimated_exposure_eur"]
            extra_exposure_eur += max(0.0, delta_exp)

            if rank_after > rank_before or delta_exp > 0:
                impact = "sneaky_trap"
                sneaky_count += 1
                expl = f"Modificare în defavoarea ta ({ca['risk_level']} → {cb['risk_level']}): {cb['plain_explanation']}"
            elif rank_after < rank_before:
                impact = "improved"
                expl = "Clauza a devenit mai echitabilă și mai sigură în v2."
            else:
                impact = "modified_terms"
                expl = "Cifre sau formulări modificate între v1 și v2 — verifică noile valori."

            changes.append(
                {
                    "clause_code": code,
                    "title": cb["title"],
                    "change_type": "modified",
                    "impact": impact,
                    "old_risk": ca["risk_level"],
                    "new_risk": cb["risk_level"],
                    "old_text": ca["original_text"],
                    "new_text": cb["original_text"],
                    "removed_words": removed_w,
                    "added_words": added_w,
                    "explanation": expl,
                }
            )

    monthly_diff = round(terms_b["monthly_amount_eur"] - terms_a["monthly_amount_eur"], 2)
    if monthly_diff > 0:
        extra_exposure_eur += monthly_diff * terms_b["contract_months"]

    verdict = (
        f"Am detectat {len(changes)} articole modificate, dintre care {sneaky_count} capcane strecurate în v2! "
        f"Scorul de siguranță a scăzut de la {score_a}/100 la {score_b}/100, crescând expunerea financiară cu ~{round(extra_exposure_eur, 2)} EUR."
        if sneaky_count > 0
        else f"Am comparat ambele versiuni ({len(changes)} modificări): scorul de siguranță s-a schimbat de la {score_a}/100 la {score_b}/100."
    )

    return {
        "safety_score_v1": score_a,
        "safety_score_v2": score_b,
        "sneaky_traps_count": sneaky_count,
        "extra_financial_exposure_eur": round(extra_exposure_eur, 2),
        "verdict": verdict,
        "changes": changes,
    }
