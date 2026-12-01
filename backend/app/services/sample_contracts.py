"""Three realistic demo contracts (RO) packed with cross-clause traps for instant live demos."""
from __future__ import annotations

SAMPLE_CONTRACTS: list[dict[str, str]] = [
    {
        "id": "chirie_capcane_ro",
        "title": "Contract de Închiriere Apartament 2 Camere (cu capcane ascunse)",
        "contract_type": "rental",
        "language": "ro",
        "description": "Chirie 650 EUR/lună pe 12 luni, cu penalități zilnice exagerate, pierderea garanției și vizite neanunțate.",
        "raw_text": """--- PAGINA 1 ---
CONTRACT DE ÎNCHIRIERE LOCUINȚĂ NR. 104 / 2026
Încheiat astăzi între Proprietar (Locator) și Chiriaș (Locatar), privind apartamentul cu 2 camere situat în București, Sector 3.

Art. 1. Obiectul și durata închirierii
Proprietarul oferă spre folosință apartamentul pentru o durată fermă de 12 luni. Chiria lunară stabilită este de 650 EUR pe lună, plătibilă până la data de 5 a fiecărei luni calendaristice.

Art. 2. Garanția de bună execuție (Depozitul)
La semnarea prezentului contract, Chiriașul achită o garanție în valoare de 1300 EUR (echivalentul a două chirii lunare). Proprietarul poate reține integral garanția fără nicio justificare contabilă sau deviz de reparații, la simpla sa apreciere privind uzura apartamentului.

--- PAGINA 2 ---
Art. 3. Întârzierea la plată și penalități
În cazul depășirii scadenței cu mai mult de 2 zile, Chiriașul datorează penalități de întârziere de 2.5% pe zi din suma restantă, penalitățile putând depăși cuantumul debitului principal fără niciun plafon maxim.

Art. 4. Dreptul de acces în imobil
Proprietarul își rezervă dreptul de a intra în apartament oricând, inclusiv în lipsa Chiriașului și fără notificare prealabilă, pentru verificări sau vizionări cu alți potențiali clienți.

--- PAGINA 3 ---
Art. 5. Denunțarea unilaterală și plecarea anticipată
Proprietarul poate înceta unilateral prezentul contract în orice moment, cu un preaviz de doar 5 zile, fără a datora despăgubiri. În schimb, dacă Chiriașul încetează contractul înainte de expirarea celor 12 luni, acesta pierde integral garanția din Art. 2 și este obligat suplimentar la plata unei despăgubiri fixe de 1950 EUR (3 chirii lunare), indiferent de motiv și chiar dacă anunță cu 60 de zile înainte.

Art. 6. Reînnoirea tacită și indexarea chiriei
Dacă Chiriașul nu notifică în scris refuzul de prelungire cu cel puțin 90 de zile înainte de expirare, contractul se prelungește automat pe încă 12 luni, iar Proprietarul poate majora unilateral chiria cu până la 20%.
""",
    },
    {
        "id": "freelance_it_ro",
        "title": "Contract Colaborare IT / Software Development B2B (Clauze abuzive)",
        "contract_type": "freelance_b2b",
        "language": "ro",
        "description": "Onorariu 3200 EUR/lună, cu răspundere nelimitată, blocaj de non-concurență 24 luni și cesiune de cod neplătit.",
        "raw_text": """--- PAGINA 1 ---
CONTRACT DE PRESTĂRI SERVICII INFORMATICE (B2B)
Încheiat între Beneficiar (Client Tech Corp) și Prestator (Dezvoltator Independent PFA/SRL).

Art. 1. Serviciile și onorariul lunar
Prestatorul va livra servicii de dezvoltare software contra unui onorariu lunar de 3200 EUR, pe o perioadă contractuală de 12 luni. Facturile au termen de plată de 45 de zile de la acceptarea livrabilului.

Art. 2. Proprietatea intelectuală înainte de plată
Toate drepturile de autor, inclusiv librăriile personale preexistente ale Prestatorului folosite în proiect, devin proprietatea exclusivă a Beneficiarului din momentul scrierii codului, chiar dacă Beneficiarul refuză achitarea facturilor aferente.

--- PAGINA 2 ---
Art. 3. Răspunderea materială nelimitată
Prestatorul răspunde cu întregul patrimoniu, fără niciun plafon maxim (răspundere nelimitată), pentru orice daună directă sau indirectă, inclusiv profit nerealizat invocat de Beneficiar ca urmare a unui bug în producție.

Art. 4. Penalități de întârziere la livrare
Pentru fiecare zi de întârziere față de estimările din sprint, Prestatorul datorează penalități de 3% pe zi din valoarea lunară a contractului, ce se rețin automat din factură.

--- PAGINA 3 ---
Art. 5. Clauza de neconcurență post-contractuală
Timp de 24 de luni după încetarea contractului din orice motiv, Prestatorul nu are voie să presteze servicii de programare Web, Mobile sau AI pentru nicio altă companie din Uniunea Europeană, fără nicio indemnizație lunară compensatoare, sub sancțiunea unei daune-interese de 25000 EUR.

Art. 6. Încetarea unilaterală de către Beneficiar
Beneficiarul poate denunța unilateral contractul de pe o zi pe alta, cu preaviz de 3 zile lucrătoare, fără motiv și fără plata muncii efectuate în luna în curs, toate obligațiile din Art. 3 și Art. 5 rămânând active.
""",
    },
    {
        "id": "saas_enterprise_ro",
        "title": "Contract Abonament Platformă Cloud SaaS (Auto-Renewal & Lock-in)",
        "contract_type": "saas",
        "language": "ro",
        "description": "Abonament 450 EUR/lună pe 12 luni, cu reînnoire tacită pe 24 luni, majorare automată de preț și taxă de export date.",
        "raw_text": """--- PAGINA 1 ---
TERMENI COMERCIALI ABONAMENT ENTERPRISE CLOUD
Încheiat între Furnizorul Cloud și Clientul B2B pentru licențierea platformei analitice.

Art. 1. Tarif și perioadă contractuală
Clientul subscrie la planul Business cu un cost lunar de 450 EUR pe lună, pe o durată inițială de 12 luni, cu un depozit inițial de configurare nerambursabil de 900 EUR.

Art. 2. Nivelul de serviciu (SLA)
Furnizorul depune eforturi rezonabile pentru disponibilitatea platformei, însă nu garantează uptime minim și nu oferă rambursări sau credite dacă serviciul este indisponibil zile întregi.

--- PAGINA 2 ---
Art. 3. Reînnoire automată și fereastră îngustă de anulare
Prezentul abonament se reînnoiește automat pe perioade succesive de 24 de luni, cu excepția cazului în care Clientul trimite o scrisoare recomandată fizică cu cel puțin 90 de zile înainte de termenul de expirare. Rezilierea anticipată obligă Clientul la achitarea integrală a tuturor lunilor rămase plus o taxă administrativă de 1350 EUR.

Art. 4. Modificarea unilaterală a prețului și blocarea datelor
Furnizorul poate majora unilateral tariful lunar cu până la 25% la fiecare reînnoire sau oricând cu 10 zile notificare, fără drept de ieșire gratuită pentru Client. La încetarea contractului, exportul bazei de date a Clientului se taxează suplimentar cu 1500 EUR, iar în caz de întârziere la plată se aplică penalități de 1.5% pe zi.
""",
    },
]


def get_sample_by_id(sample_id: str) -> dict[str, str] | None:
    for item in SAMPLE_CONTRACTS:
        if item["id"] == sample_id:
            return item
    return None
