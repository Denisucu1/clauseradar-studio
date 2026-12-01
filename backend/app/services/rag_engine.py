"""Grounded RAG (Retrieval-Augmented Generation) engine with mandatory page & clause citations."""
from __future__ import annotations

import re
from typing import Any

from app.services.ai_gateway import ask_llm
from app.services.risk_engine import compute_text_embedding

# Everyday user words mapped to legal contract vocabulary so human questions match legalese clauses
_SYNONYM_GROUPS: list[set[str]] = [
    {"plec", "pleca", "plecare", "renunt", "reziliez", "reziliere", "inceta", "incetare", "denuntare", "anticipat", "devreme", "preaviz"},
    {"garantie", "garantia", "depozit", "depozitul", "retinere", "retine", "inapoi", "restituie"},
    {"intarzii", "intarziere", "penalitati", "penalitate", "amenda", "scadenta", "restanta"},
    {"intra", "vizita", "vizionari", "acces", "neanuntat", "cheie", "intimitate", "lipsa"},
    {"scumpire", "mareste", "marire", "majora", "indexare", "tarif", "tariful"},
    {"prelungeste", "prelungire", "reinnoieste", "reinnoire", "automat", "tacit"},
    {"cod", "codul", "autor", "intelectuala", "librarii", "drepturi", "proprietate"},
    {"concurenta", "neconcurenta", "angajez", "interdictie", "domeniu"},
    {"raspundere", "daune", "patrimoniu", "nelimitata", "plafon", "bug"},
]

_QUERY_STOPWORDS = {
    "pot", "poate", "mai", "din", "inainte", "dupa", "apartament", "contract", "contractul",
    "chirias", "chiriasul", "proprietar", "proprietarul", "care", "este", "sunt", "daca",
    "cum", "cat", "cand", "unde", "pentru", "fara", "sau", "luni", "zile", "ceva", "marca", "ofera",
}


def _normalize_ro(text: str) -> str:
    table = str.maketrans("ăâîșțĂÂÎȘȚşţ", "aaistAAISTst")
    return text.translate(table).lower()


def _token_matches_concept(word: str, concept: str) -> bool:
    if word == concept:
        return True
    if len(word) >= 5 and len(concept) >= 5 and word[:5] == concept[:5]:
        return True
    return False


def _expand_query_concepts(question: str) -> tuple[set[str], set[str]]:
    norm_q = _normalize_ro(question)
    raw_words = {
        w for w in re.findall(r"[a-z0-9]{3,}", norm_q) if w not in _QUERY_STOPWORDS and not w.isdigit()
    }
    expanded = set(raw_words)
    for group in _SYNONYM_GROUPS:
        if any(_token_matches_concept(w, g) for w in raw_words for g in group):
            expanded.update(group)
    return raw_words, expanded


def _cosine_similarity(vec_a: list[float], vec_b: list[float]) -> float:
    if not vec_a or not vec_b or len(vec_a) != len(vec_b):
        return 0.0
    return sum(a * b for a, b in zip(vec_a, vec_b))


def answer_contract_question(question: str, clauses: list[Any]) -> dict[str, Any]:
    """Retrieve the most relevant clauses by vector + concept similarity and answer strictly from them."""
    query_vec = compute_text_embedding(question)
    raw_words, expanded_terms = _expand_query_concepts(question)

    scored: list[tuple[float, Any]] = []
    for clause in clauses:
        vec_score = max(0.0, _cosine_similarity(query_vec, clause.embedding or []))
        clause_norm = _normalize_ro(f"{clause.clause_code} {clause.title} {clause.original_text}")
        clause_tokens = set(re.findall(r"[a-z0-9]{3,}", clause_norm))

        hits = sum(
            1 for term in expanded_terms if any(_token_matches_concept(tok, term) for tok in clause_tokens)
        )
        direct_hits = sum(
            1 for term in raw_words if any(_token_matches_concept(tok, term) for tok in clause_tokens)
        )
        if hits == 0 and direct_hits == 0:
            continue

        concept_score = min(1.0, (hits + direct_hits) / 4.0)
        combined = round(0.35 * vec_score + 0.65 * concept_score, 4)
        if combined >= 0.15:
            scored.append((combined, clause))

    scored.sort(key=lambda pair: pair[0], reverse=True)
    top_matches = scored[:3]

    if not top_matches:
        return {
            "answer": (
                "Nu am găsit în acest contract nicio clauză care să reglementeze direct întrebarea ta. "
                "Îți recomand să ceri clarificarea în scris înainte de semnare!"
            ),
            "grounded": True,
            "provider": "deterministic-local",
            "citations": [],
        }

    citations = [
        {
            "clause_id": cl.id,
            "clause_code": cl.clause_code,
            "title": cl.title,
            "page_number": cl.page_number,
            "risk_level": cl.risk_level,
            "relevance_score": score,
            "exact_quote": cl.original_text.strip()[:600],
        }
        for score, cl in top_matches
    ]

    context_block = "\n\n".join(
        f"[{c['clause_code']} | Pagina {c['page_number']} | Risc: {c['risk_level']}]\n{cl.original_text}"
        for (_, cl), c in zip(top_matches, citations)
    )

    llm_reply = ask_llm(
        system_prompt=(
            "Ești un consilier juridic și financiar clar și prietenos. Răspunde în limba română simplă DOAR pe baza "
            "clauzelor extrase mai jos. Citează obligatoriu articolul și pagina (ex. [Art. 5, Pag. 3]). Nu inventa nimic."
        ),
        user_prompt=f"ÎNTREBAREA UTILIZATORULUI: {question}\n\nCLAUZE DOVEDITOARE DIN CONTRACT:\n{context_block}",
    )

    if llm_reply:
        return {
            "answer": llm_reply,
            "grounded": True,
            "provider": "cloud-or-local-llm",
            "citations": citations,
        }

    # 100% Free Deterministic Grounded Answer built directly from the top retrieved clause(s)
    best_clause = top_matches[0][1]
    parts = [
        f"Conform **{best_clause.clause_code} ({best_clause.title})** de la **Pagina {best_clause.page_number}**: "
        f"{best_clause.plain_explanation}",
        f'Citat exact din contract: *"{best_clause.original_text.strip()[:500]}"*',
    ]
    if best_clause.recommended_rewrite:
        parts.append(f"Ce poți cere la schimb: {best_clause.recommended_rewrite}")

    return {
        "answer": "\n\n".join(parts),
        "grounded": True,
        "provider": "deterministic-local",
        "citations": citations,
    }
