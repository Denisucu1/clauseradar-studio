"""Deterministic Clause Risk Analyzer, Cross-Clause Trap Graph Builder, and Lightweight Vectorizer."""
from __future__ import annotations

import hashlib
import math
import re
from typing import Any

# Lightweight 64-dim hashed bag-of-ngrams embedding so semantic search works 100% offline with zero GPU/API cost
EMBEDDING_DIM = 64


def compute_text_embedding(text: str) -> list[float]:
    """Turn text into a normalized 64-number semantic fingerprint (diacritic-agnostic, cosine-searchable)."""
    vec = [0.0] * EMBEDDING_DIM
    normalized = text.translate(str.maketrans("ăâîșțĂÂÎȘȚşţ", "aaistAAISTst")).lower()
    tokens = re.findall(r"[a-z0-9]{3,}", normalized)
    if not tokens:
        return vec

    features = list(tokens) + [f"{tokens[i]}_{tokens[i + 1]}" for i in range(len(tokens) - 1)]
    for feat in features:
        digest = hashlib.blake2b(feat.encode("utf-8"), digest_size=4).digest()
        idx = int.from_bytes(digest[:2], "little") % EMBEDDING_DIM
        sign = 1.0 if (digest[2] % 2 == 0) else -1.0
        vec[idx] += sign

    norm = math.sqrt(sum(v * v for v in vec)) or 1.0
    return [round(v / norm, 5) for v in vec]


def extract_financial_terms(raw_text: str) -> dict[str, Any]:
    """Extract key monetary & timeline parameters from contract text for the What-If Math Simulator."""
    text = raw_text.replace(",", ".")

    def _find_eur(patterns: list[str], default: float) -> float:
        for pat in patterns:
            m = re.search(pat, text, flags=re.IGNORECASE)
            if m:
                try:
                    return float(m.group(1))
                except ValueError:
                    pass
        return default

    monthly_eur = _find_eur(
        [
            r"(?:chiri[ae]\s+lunar[ăa]|onorariu(?:l)?\s+lunar|cost\s+lunar|tarif(?:ul)?\s+lunar|rent)[^\d]{0,35}(\d+(?:\.\d+)?)\s*(?:EUR|€|euro)",
            r"(\d+(?:\.\d+)?)\s*(?:EUR|€|euro)\s*(?:/\s*lun[ăa]|pe\s+lun[ăa]|lunar|per\s+month)",
        ],
        default=500.0,
    )
    deposit_eur = _find_eur(
        [
            r"(?:garan[țt]i[ae]|depozit[^\d]{0,25})[^\d]{0,35}(\d+(?:\.\d+)?)\s*(?:EUR|€|euro)",
        ],
        default=0.0,
    )
    early_exit_penalty_eur = _find_eur(
        [
            r"(?:desp[ăa]gubir[ei]\s+fix[ăe]|tax[ăa]\s+administrativ[ăa]|daune-interese)[^\d]{0,30}(\d+(?:\.\d+)?)\s*(?:EUR|€|euro)",
        ],
        default=0.0,
    )
    daily_penalty_pct = _find_eur(
        [
            r"penalit[ăa][țt]i[^\d]{0,30}(\d+(?:\.\d+)?)\s*%\s*(?:pe\s+zi|/\s*zi|per\s+day)",
            r"(\d+(?:\.\d+)?)\s*%\s*(?:pe\s+zi|/\s*zi)",
        ],
        default=0.1,
    )

    months_match = re.search(r"durat[ăa][^\d]{0,25}(\d+)\s*luni", text, flags=re.IGNORECASE)
    contract_months = int(months_match.group(1)) if months_match else 12

    notice_match = re.search(r"(\d+)\s*(?:de\s+)?zile\s+înainte", text, flags=re.IGNORECASE)
    notice_days = int(notice_match.group(1)) if notice_match else 30

    return {
        "monthly_amount_eur": monthly_eur,
        "contract_months": contract_months,
        "deposit_eur": deposit_eur,
        "early_exit_penalty_eur": early_exit_penalty_eur,
        "daily_late_penalty_pct": daily_penalty_pct,
        "notice_days": notice_days,
    }


# Rule patterns: (category, severity, regex, plain Romanian explanation, safer rewrite suggestion, exposure multiplier)
_RISK_RULES: list[tuple[str, str, str, str, str, float]] = [
    (
        "deposit_forfeiture",
        "critical",
        r"(re[țt]ine\s+integral\s+garan[țt]ia|pierde\s+integral\s+garan[țt]ia|f[ăa]r[ăa]\s+nicio\s+justificare|nerambursabil)",
        "Risc major de pierdere a banilor din garanție fără dovezi sau facturi de reparații.",
        "Garanția se restituie în maximum 15 zile de la predare și poate fi reținută doar pe bază de proces-verbal și facturi doveditoare pentru stricăciuni reale (excluzând uzura normală).",
        2.0,
    ),
    (
        "excessive_penalty",
        "critical",
        r"(\b[1-9](?:\.\d+)?\s*%\s*pe\s+zi|dep[ăa][șs]i\s+cuantumul\s+debitului|f[ăa]r[ăa]\s+niciun\s+plafon)",
        "Penalitățile zilnice sunt uriașe (peste 1%/zi = peste 365%/an!) și nu au plafon maxim, putând dubla datoria rapid.",
        "Penalitățile de întârziere sunt de 0.05% pe zi de întârziere, după o perioadă de grație de 5 zile lucrătoare, fără a putea depăși 10% din suma restantă.",
        3.0,
    ),
    (
        "privacy_or_access_abuse",
        "critical",
        r"(intra\s+în\s+apartament\s+oricând|f[ăa]r[ăa]\s+notificare\s+prealabil[ăa]|în\s+lipsa\s+chiria[șs]ului)",
        "Îți încalcă intimitatea și folosința liniștită: proprietarul poate intra peste tine neanunțat.",
        "Accesul Proprietarului este permis doar cu acordul Chiriașului și cu o notificare scrisă transmisă cu minimum 48 de ore înainte (exceptând avariile urgente de apă/gaze/incendiu).",
        1.0,
    ),
    (
        "unilateral_termination",
        "critical",
        r"(înceta\s+unilateral|denun[țt]a\s+unilateral|preaviz\s+de\s+(?:doar\s+)?[1-9]\s+zile|f[ăa]r[ăa]\s+plata\s+muncii|desp[ăa]gubir[ei]\s+fix[ăe])",
        "Dezechilibru sever la reziliere: partea cealaltă te poate da afară imediat fără costuri, dar tu plătești sume mari dacă pleci.",
        "Oricare dintre părți poate denunța unilateral contractul cu un preaviz simetric de 30 de zile calendaristice, cu achitarea la zi a serviciilor/zilelor efectiv consumate și fără penalități suplimentare.",
        3.0,
    ),
    (
        "unlimited_liability",
        "critical",
        r"(r[ăa]spundere\s+nelimitat[ăa]|[îi]ntregul\s+patrimoniu|profit\s+nerealizat)",
        "Răspundere financiară nelimitată: pentru o singură greșeală ți se pot cere despăgubiri mai mari decât tot ce ai câștigat din contract.",
        "Răspunderea totală cumulată a Prestatorului este limitată la valoarea sumelor efectiv încasate în ultimele 3 luni anterioare evenimentului, fiind excluse daunele indirecte sau profitul nerealizat.",
        6.0,
    ),
    (
        "ip_grab_noncompete",
        "critical",
        r"(libr[ăa]riile\s+personale\s+preexistente|chiar\s+dac[ăa]\s+beneficiarul\s+refuz[ăa]\s+achitarea|nu\s+are\s+voie\s+s[ăa]\s+presteze|f[ăa]r[ăa]\s+nicio\s+indemniza[țt]ie)",
        "Capcană dublă pe drepturi de autor și carieră: îți pot lua codul fără să te plătească și îți blochează dreptul de a munci în domeniu.",
        "Drepturile patrimoniale asupra livrabilelor noi se transferă exclusiv la momentul achitării integrale a facturii; uneltele preexistente rămân ale Prestatorului, iar orice neconcurență vizează strict clienții direcți pe max. 6 luni contra unei indemnizații lunare de 50%.",
        5.0,
    ),
    (
        "hidden_auto_renewal",
        "warning",
        r"(prelunge[șs]te\s+automat|re[îi]nnoie[șs]te\s+automat|cel\s+pu[țt]in\s+(?:60|90)\s+de\s+zile|scrisoare\s+recomandat[ăa]\s+fizic[ăa])",
        "Reînnoire automată tip 'lock-in': dacă uiți să anunți cu 60-90 zile înainte, rămâi blocat pe încă 1-2 ani.",
        "Prelungirea contractului se face doar prin acord scris (inclusiv email) cu 30 de zile înainte de expirare, sau cu drept de încetare oricând după perioada inițială cu preaviz de 30 de zile.",
        2.0,
    ),
    (
        "unilateral_price_or_data_lock",
        "warning",
        r"(majora\s+unilateral|exportul\s+bazei\s+de\s+date[^\n]{0,40}taxeaz[ăa]|nu\s+garanteaz[ăa]\s+uptime)",
        "Prețul poate fi mărit fără acordul tău sau ți se cere o taxă ascunsă ca să îți recuperezi propriile date la final.",
        "Orice ajustare de tarif necesită notificare cu 60 de zile înainte și îți oferă dreptul de reziliere fără costuri; exportul complet al datelor tale în format standard (CSV/JSON) este gratuit la încetare.",
        1.5,
    ),
]


# Cross-clause trap combinations: when Clause A + Clause B coexist in the same contract, danger multiplies!
_TRAP_COMBINATIONS: list[tuple[str, str, str, str]] = [
    (
        "deposit_forfeiture",
        "unilateral_termination",
        "critical",
        "Capcană Dublă la Plecare: Dacă pleci mai devreme, pierzi ȘI garanția reținută discreționar, ȘI plătești despăgubirea de reziliere anticipată!",
    ),
    (
        "excessive_penalty",
        "unlimited_liability",
        "critical",
        "Spirala Datoriilor Fără Plafon: Penalitățile zilnice mari se combină cu lipsa unui plafon maxim de răspundere — expunere financiară necontrolată!",
    ),
    (
        "ip_grab_noncompete",
        "unilateral_termination",
        "critical",
        "Blocaj Total de Carieră: Clientul poate opri contractul în 3 zile fără bani, dar tu rămâi fără drepturi pe cod ȘI cu interdicție de a lucra în domeniu!",
    ),
    (
        "hidden_auto_renewal",
        "unilateral_price_or_data_lock",
        "warning",
        "Efectul de 'Captivitate Comercială': Reînnoirea automată te prinde pe încă un ciclu chiar când furnizorul mărește unilateral tariful!",
    ),
]


def analyze_contract_clauses(raw_clauses: list[dict], financial_terms: dict[str, Any]) -> tuple[list[dict], list[dict], int, str]:
    """Score each clause, build cross-clause trap graph edges, and compute overall 0..100 safety score."""
    monthly = float(financial_terms.get("monthly_amount_eur") or 500.0)
    enriched: list[dict] = []
    by_category: dict[str, list[str]] = {}

    penalty_points = 0

    for item in raw_clauses:
        text = item["original_text"]
        matched_cat = "balanced"
        matched_level = "safe"
        explanation = "Clauză standard descriptivă, fără obligații abuzive sau penalități ascunse detectate."
        rewrite = ""
        exposure = 0.0
        clause_cats: list[str] = []

        for cat, level, pattern, expl, rew, mult in _RISK_RULES:
            if re.search(pattern, text, flags=re.IGNORECASE):
                clause_cats.append(cat)
                # Prefer critical over warning, and keep the first primary match or upgrade from warning -> critical
                if matched_cat == "balanced" or (matched_level != "critical" and level == "critical"):
                    matched_cat = cat
                    matched_level = level
                    explanation = expl
                    rewrite = rew
                    exposure = round(monthly * mult, 2)

        if matched_level == "critical":
            penalty_points += 18
        elif matched_level == "warning":
            penalty_points += 9

        for cat in (clause_cats or ["balanced"]):
            by_category.setdefault(cat, []).append(item["clause_code"])

        enriched.append(
            {
                **item,
                "risk_level": matched_level,
                "risk_category": matched_cat,
                "plain_explanation": explanation,
                "recommended_rewrite": rewrite,
                "estimated_exposure_eur": exposure,
                "embedding": compute_text_embedding(f"{item['title']} {text}"),
            }
        )

    # Build Cross-Clause Trap Graph edges across distinct articles
    trap_edges: list[dict] = []
    seen_pairs: set[tuple[str, str]] = set()
    for cat_a, cat_b, severity, message in _TRAP_COMBINATIONS:
        codes_a = by_category.get(cat_a, [])
        codes_b = by_category.get(cat_b, [])
        pair_found = False
        for source_code in codes_a:
            for target_code in codes_b:
                pair_key = tuple(sorted((source_code, target_code)))
                if source_code != target_code and pair_key not in seen_pairs:
                    seen_pairs.add(pair_key)
                    trap_edges.append(
                        {
                            "source": source_code,
                            "target": target_code,
                            "severity": severity,
                            "title": f"{source_code} ↔ {target_code}",
                            "explanation": message,
                        }
                    )
                    penalty_points += 8
                    pair_found = True
                    break
            if pair_found:
                break

    safety_score = max(8, min(100, 100 - penalty_points))
    crit_count = sum(1 for c in enriched if c["risk_level"] == "critical")
    warn_count = sum(1 for c in enriched if c["risk_level"] == "warning")

    if crit_count == 0 and warn_count == 0:
        summary = "Contract echilibrat: nu am detectat clauze abuzive sau capcane încrucișate."
    else:
        summary = (
            f"Atenție! Scor de siguranță {safety_score}/100: am identificat {crit_count} clauze critice (roșii), "
            f"{warn_count} atenționări (galbene) și {len(trap_edges)} capcane încrucișate între articole."
        )

    return enriched, trap_edges, safety_score, summary
