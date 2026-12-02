import { useState } from "react";
import { BookOpenCheck, Send } from "lucide-react";
import { api } from "../api";
import type { AskContractResponse, CitationItem } from "../types";

interface Props {
  contractId: number;
  onJumpToCitation: (citation: CitationItem) => void;
}

const QUICK_QUESTIONS = [
  "Pot să plec mai devreme înainte de termen?",
  "În ce condiții îmi poate opri garanția?",
  "Cât plătesc dacă întârzii plata facturii?",
  "Se prelungește automat contractul?",
];

export function RagChatPanel({ contractId, onJumpToCitation }: Props) {
  const [question, setQuestion] = useState("");
  const [loading, setLoading] = useState(false);
  const [history, setHistory] = useState<Array<{ q: string; res: AskContractResponse }>>([]);

  const submitQuestion = async (qText: string) => {
    const trimmed = qText.trim();
    if (!trimmed || loading) return;
    setLoading(true);
    setQuestion("");
    try {
      const res = await api.askQuestion(contractId, trimmed);
      setHistory((prev) => [{ q: trimmed, res }, ...prev]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-4">
      <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-4 space-y-3">
        <div className="flex items-center gap-2">
          <BookOpenCheck className="w-4 h-4 text-emerald-400" />
          <h3 className="text-sm font-semibold text-white">
            Întreabă Contractul (RAG cu Citate Obligatorii pe Pagină)
          </h3>
        </div>

        {/* Quick 1-click Demo Questions */}
        <div className="flex flex-wrap gap-1.5">
          {QUICK_QUESTIONS.map((q) => (
            <button
              key={q}
              onClick={() => submitQuestion(q)}
              className="text-[11px] px-2.5 py-1 rounded-full bg-slate-800 hover:bg-indigo-600/40 border border-slate-700 text-slate-200 transition cursor-pointer"
            >
              {q}
            </button>
          ))}
        </div>

        {/* Search Input */}
        <form
          onSubmit={(e) => {
            e.preventDefault();
            submitQuestion(question);
          }}
          className="flex gap-2"
        >
          <input
            type="text"
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            placeholder="Scrie orice întrebare (ex. Poate intra proprietarul neanunțat?)..."
            className="flex-1 bg-slate-950 border border-slate-700 rounded-xl px-3.5 py-2 text-xs text-white focus:outline-none focus:border-indigo-500"
          />
          <button
            type="submit"
            disabled={loading}
            className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl bg-indigo-600 hover:bg-indigo-500 disabled:opacity-50 text-white text-xs font-semibold cursor-pointer"
          >
            <Send className="w-3.5 h-3.5" />
            {loading ? "Caut..." : "Întreabă"}
          </button>
        </form>
      </div>

      {/* Grounded Answers & Clickable Page Citations */}
      <div className="space-y-3">
        {history.map((item, idx) => (
          <div key={idx} className="rounded-xl border border-slate-800 bg-slate-900/80 p-4 space-y-3">
            <div className="text-xs font-semibold text-indigo-300">Întrebare: „{item.q}”</div>
            <p className="text-xs text-slate-200 whitespace-pre-line leading-relaxed">{item.res.answer}</p>

            {item.res.citations.length > 0 && (
              <div className="pt-2 border-t border-slate-800 space-y-1.5">
                <div className="text-[11px] text-slate-400 font-medium">
                  Dovezi exacte în document (click pentru a sări la clauză în stânga):
                </div>
                <div className="flex flex-wrap gap-2">
                  {item.res.citations.map((cit) => (
                    <button
                      key={cit.clause_id}
                      onClick={() => onJumpToCitation(cit)}
                      className="text-left px-2.5 py-1.5 rounded-lg bg-slate-950 hover:bg-indigo-950/50 border border-indigo-500/40 text-xs text-indigo-200 transition cursor-pointer"
                    >
                      📍 <span className="font-mono font-bold">{cit.clause_code}</span> • Pag. {cit.page_number} (
                      {cit.title})
                    </button>
                  ))}
                </div>
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}
