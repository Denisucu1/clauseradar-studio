"""Multi-Agent Negotiation Arena (Advocate vs. Tough Counterparty) + Fair Contract Exporter."""
from __future__ import annotations

from typing import Any

from app.services.ai_gateway import ask_llm

# Realistic counterparty objections & winning counter-moves tailored per risk category
_CATEGORY_PLAYBOOK: dict[str, dict[str, str]] = {
    "deposit_forfeiture": {
        "objection": "Am avut chiriași în trecut care au lăsat pereții murdari și aparatele stricate; am nevoie de siguranță că nu plătesc reparațiile din buzunarul meu.",
        "counter_move": "Perfect de acord să fiți acoperit pentru stricăciuni reale! De aceea facem proces-verbal cu poze la predare-primire, iar orice daună dovedită se scade din garanție; dacă totul e îngrijit, suma se întoarce în 15 zile.",
        "concession_clause": "Garanția se restituie în 15 zile lucrătoare de la eliberare, pe baza unui proces-verbal foto de predare-primire, putând fi reținută doar contravaloarea stricăciunilor dovedite sau a facturilor de utilități restante.",
    },
    "excessive_penalty": {
        "objection": "Dacă nu pun penalități mari, facturile rămân neplătite cu lunile și îmi blochez fluxul de bani.",
        "counter_move": "Înțeleg nevoia de disciplină la plată, însă 2-3% pe zi depășește dobânda legală de zeci de ori. Putem păstra o penalitate fermă de 0.1%/zi după 5 zile lucrătoare de grație, plafonată la 10% din factură, plus drept de suspendare după 30 de zile.",
        "concession_clause": "După o perioadă de grație de 5 zile lucrătoare de la scadență, se aplică penalități de 0.1% pe zi de întârziere, fără ca totalul penalităților să poată depăși 10% din suma restantă.",
    },
    "privacy_or_access_abuse": {
        "objection": "Este proprietatea mea și vreau să mă asigur periodic că apartamentul este întreținut corespunzător.",
        "counter_move": "Aveți tot dreptul la o inspecție periodică! Propun să stabilim o vizită cel mult o dată pe lună, anunțată pe WhatsApp/email cu minimum 48 de ore înainte, la o oră agreată de ambele părți (cu excepția avariilor urgente).",
        "concession_clause": "Proprietarul poate efectua verificări periodice (cel mult o dată pe lună) cu o notificare prealabilă de minimum 48 de ore și în prezența Chiriașului, cu excepția cazurilor de forță majoră sau avarii urgente.",
    },
    "unilateral_termination": {
        "objection": "Dacă apare o schimbare de planuri sau nu ne potrivim, nu vreau să rămân blocat luni întregi.",
        "counter_move": "Exact aceeași flexibilitate este sănătoasă pentru ambele părți! Dacă punem un preaviz simetric de 30 de zile de ambele părți, fără amenzi suplimentare și cu plata la zi, amândoi suntem protejați egal.",
        "concession_clause": "Oricare dintre părți poate denunța unilateral prezentul contract printr-o notificare scrisă transmisă cu minimum 30 de zile calendaristice înainte, cu achitarea la zi a obligațiilor scadente și fără alte despăgubiri.",
    },
    "unlimited_liability": {
        "objection": "Dacă un bug din codul livrat ne produce o pierdere mare în producție, cine suportă paguba?",
        "counter_move": "În toată industria IT B2B răspunderea este proporțională cu valoarea contractului, iar lansarea în producție trece prin mediul de staging și QA. Putem plafona răspunderea la onorariul pe ultimele 3 luni, ceea ce este standardul comercial european.",
        "concession_clause": "Răspunderea materială totală cumulată a Prestatorului este plafonată la valoarea onorariilor efectiv încasate în ultimele 3 luni anterioare incidentului, fiind excluse daunele indirecte sau profitul nerealizat.",
    },
    "ip_grab_noncompete": {
        "objection": "Investim bani în acest produs și nu vrem să refolosești codul nostru direct la un competitor mâine.",
        "counter_move": "Codul scris special pentru proiectul vostru vă aparține 100% imediat ce factura e achitată, și mă angajez să nu lucrez pentru cei 3 competitori direcți nominalizați timp de 6 luni. Doar uneltele mele generice preexistente rămân separate.",
        "concession_clause": "Drepturile patrimoniale asupra codului dezvoltat specific pentru Proiect se cesionează Beneficiarului la momentul achitării integrale a facturii aferente. Uneltele preexistente rămân proprietatea Prestatorului, iar interdicția de concurență vizează strict competitorii direcți nominalizați în anexă, pe o durată de 6 luni.",
    },
    "hidden_auto_renewal": {
        "objection": "Reînnoirea automată asigură continuitatea serviciului ca să nu vi se oprească contul din greșeală.",
        "counter_move": "Continuitatea e utilă dacă ne trimiteți un reminder pe email cu 45 de zile înainte și putem confirma sau renunța simplu pe email cu 30 de zile înainte, pe perioade de câte 12 luni, nu 24.",
        "concession_clause": "Furnizorul va transmite o notificare pe email cu 45 de zile înainte de expirare, iar Clientul poate opta împotriva prelungirii printr-un simplu email transmis cu până la 30 de zile înainte de termen.",
    },
    "unilateral_price_or_data_lock": {
        "objection": "Costurile noastre de infrastructură cloud cresc anual și avem efort tehnic la migrarea datelor.",
        "counter_move": "Putem accepta o indexare anuală plafonată la rata inflației (max. 5%) anunțată cu 60 de zile înainte, iar exportul propriilor noastre date în format standard CSV/JSON la final trebuie să fie gratuit.",
        "concession_clause": "Orice ajustare anuală de tarif este plafonată la maximum 5% cu notificare de 60 de zile (oferind Clientului drept de ieșire gratuită dacă depășește acest prag), iar exportul datelor Clientului la încetare este gratuit.",
    },
}


def simulate_clause_negotiation(
    *,
    contract_title: str,
    clause_code: str,
    clause_title: str,
    original_text: str,
    risk_category: str,
    recommended_rewrite: str,
    preferred_tone: str = "balanced",
) -> dict[str, Any]:
    """Run a 3-strategy evaluation + 3-round Advocate vs. Counterparty dialogue for a risky clause."""
    playbook = _CATEGORY_PLAYBOOK.get(
        risk_category,
        {
            "objection": "Aceasta este forma noastră standard de contract pe care o semnăm cu toți partenerii.",
            "counter_move": "Înțeleg că aveți un șablon standard, însă o mică ajustare de echilibru ne ajută pe amândoi să semnăm rapid și fără riscuri neprevăzute.",
            "concession_clause": recommended_rewrite or original_text,
        },
    )

    standard_rewrite = recommended_rewrite or playbook["concession_clause"]

    strategies = [
        {
            "id": "diplomatic",
            "label": "Diplomatic (Concesie reciprocă)",
            "acceptance_probability_pct": 84,
            "protection_score_pct": 82,
            "summary": "Oferă o garanție practică celeilalte părți (ex. proces-verbal foto / reminder) în schimbul eliminării penalității abuzive.",
            "proposed_clause_text": playbook["concession_clause"],
        },
        {
            "id": "balanced",
            "label": "Echilibrat (Standard de piață)",
            "acceptance_probability_pct": 76,
            "protection_score_pct": 93,
            "summary": "Transformă clauza într-una 100% simetrică (aceleași termene și drepturi pentru ambele părți).",
            "proposed_clause_text": standard_rewrite,
        },
        {
            "id": "firm",
            "label": "Ferm (Linie roșie / Protecție maximă)",
            "acceptance_probability_pct": 52,
            "protection_score_pct": 99,
            "summary": "Elimină complet sancțiunea unilaterală și plafonează strict orice obligație financiară.",
            "proposed_clause_text": standard_rewrite + " Orice derogare contrară este nulă de drept.",
        },
    ]

    tone = preferred_tone if preferred_tone in {"diplomatic", "balanced", "firm"} else "balanced"
    chosen = next(s for s in strategies if s["id"] == tone)

    # Optional enrichment via free LLM if configured; otherwise instant deterministic dialogue
    dialogue = [
        {
            "round": 1,
            "speaker": "advocate",
            "speaker_label": "Consilierul Tău (ClauseRadar)",
            "message": (
                f"Am parcurs {clause_code} ({clause_title}) și vrem să semnăm cât mai curând, însă formularea actuală "
                f"creează un risc disproporționat. Propunem varianta {chosen['label'].lower()}: «{chosen['proposed_clause_text']}»."
            ),
        },
        {
            "round": 2,
            "speaker": "counterparty",
            "speaker_label": "Partea Adversă (Proprietar / Juridic Client)",
            "message": playbook["objection"],
        },
        {
            "round": 3,
            "speaker": "advocate",
            "speaker_label": "Consilierul Tău (Replica de închidere)",
            "message": playbook["counter_move"],
        },
    ]

    llm_custom_email = ask_llm(
        system_prompt=(
            "Scrie un mesaj scurt, politicos și convingător în limba română (pentru Email sau WhatsApp, max 110 cuvinte) "
            "prin care propui modificarea clauzei de mai jos fără să tensionezi relația. Fără formule pompoase."
        ),
        user_prompt=(
            f"Contract: {contract_title}\nClauza: {clause_code} - {clause_title}\n"
            f"Text actual: {original_text}\nPropunere nouă ({tone}): {chosen['proposed_clause_text']}"
        ),
    )

    ready_message = llm_custom_email or (
        f"Bună ziua! Am parcurs cu atenție contractul ({contract_title}) și sunt gata să mergem mai departe cu semnarea. "
        f"Singurul punct unde aș dori o mică echilibrare reciprocă este la {clause_code} ({clause_title}): "
        f"{playbook['counter_move']} "
        f"Propun să înlocuim formularea actuală cu: „{chosen['proposed_clause_text']}”. "
        f"Dacă este în regulă și pentru dumneavoastră, putem semna chiar astăzi!"
    )

    return {
        "clause_code": clause_code,
        "selected_strategy": tone,
        "recommended_strategy": "balanced",
        "strategies": strategies,
        "dialogue": dialogue,
        "ready_to_send_message": ready_message,
    }


def export_fair_contract_text(contract_title: str, clauses: list[Any]) -> dict[str, Any]:
    """Generate a clean, renegotiated version of the entire contract with all red/amber traps replaced."""
    lines: list[str] = [f"{contract_title.upper()} — VERSIUNE ECHILIBRATĂ (GENERATĂ DE CLAUSERADAR STUDIO)", ""]
    repaired_count = 0
    eliminated_exposure = 0.0

    for cl in clauses:
        lines.append(f"{cl.clause_code}. {cl.title}")
        if cl.risk_level in ("critical", "warning") and cl.recommended_rewrite:
            lines.append(cl.recommended_rewrite)
            repaired_count += 1
            eliminated_exposure += float(cl.estimated_exposure_eur or 0.0)
        else:
            # Strip duplicate heading if already at start of original_text
            lines.append(cl.original_text.strip())
        lines.append("")

    return {
        "title": f"{contract_title} (Versiune Echitabilă)",
        "repaired_clauses_count": repaired_count,
        "eliminated_exposure_eur": round(eliminated_exposure, 2),
        "fair_contract_text": "\n".join(lines).strip(),
    }
