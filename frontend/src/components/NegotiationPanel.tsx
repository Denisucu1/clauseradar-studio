import { useEffect, useState } from "react";
import { Check, Copy, Download, Scale, Swords } from "lucide-react";
import { api } from "../api";
import type { ClauseItem, NegotiateClauseResponse } from "../types";

interface Props {
  contractId: number;
  clauses: ClauseItem[];
  activeClause: ClauseItem | null;
  onSelectClause: (clause: ClauseItem) => void;
}

export function NegotiationPanel({ contractId, clauses, activeClause, onSelectClause }: Props) {
  const riskyClauses = clauses.filter((c) => c.risk_level !== "safe");
  const target = activeClause && activeClause.risk_level !== "safe" ? activeClause : riskyClauses[0] || clauses[0];

  const [tone, setTone] = useState<"diplomatic" | "balanced" | "firm">("balanced");
  const [result, setResult] = useState<NegotiateClauseResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [copied, setCopied] = useState(false);

  useEffect(() => {
    if (!target) return;
    let mounted = true;
    setLoading(true);
    api
      .negotiateClause(contractId, target.id, tone)
      .then((res) => {
        if (mounted) setResult(res);
      })
      .finally(() => {
        if (mounted) setLoading(false);
      });
    return () => {
      mounted = false;
    };
  }, [contractId, target?.id, tone]);

  const handleCopy = async () => {
    if (!result) return;
    await navigator.clipboard.writeText(result.ready_to_send_message);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  const handleDownloadFairContract = async () => {
    const exported = await api.exportFairContract(contractId);
    const blob = new Blob([exported.fair_contract_text], { type: "text/plain;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `${exported.title.replace(/\s+/g, "_")}.txt`;
    a.click();
    URL.revokeObjectURL(url);
  };

  if (!target) {
    return <p className="text-xs text-slate-400">Selectează un contract pentru a deschide Arena de Negociere.</p>;
  }

  return (
    <div className="space-y-4">
      {/* Clause Selector + Full Fair Export Button */}
      <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-4 flex flex-wrap items-center justify-between gap-3">
        <div className="flex items-center gap-2">
          <Swords className="w-4 h-4 text-indigo-400" />
          <select
            value={target.id}
            onChange={(e) => {
              const found = clauses.find((c) => c.id === Number(e.target.value));
              if (found) onSelectClause(found);
            }}
            className="bg-slate-950 border border-slate-700 rounded-lg px-3 py-1.5 text-xs text-white"
          >
            {(riskyClauses.length ? riskyClauses : clauses).map((c) => (
              <option key={c.id} value={c.id}>
                {c.clause_code} — {c.title}
              </option>
            ))}
          </select>
        </div>

        <button
          onClick={handleDownloadFairContract}
          className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-emerald-600 hover:bg-emerald-500 text-white text-xs font-semibold transition cursor-pointer"
        >
          <Download className="w-3.5 h-3.5" />
          Descarcă Tot Contractul Reparat
        </button>
      </div>

      {/* 3 Strategy Cards */}
      {result && (
        <>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-2.5">
            {result.strategies.map((st) => {
              const active = st.id === tone;
              return (
                <button
                  key={st.id}
                  onClick={() => setTone(st.id)}
                  className={`text-left rounded-xl border p-3 transition cursor-pointer ${
                    active
                      ? "border-indigo-500 bg-indigo-950/35 ring-1 ring-indigo-500"
                      : "border-slate-800 bg-slate-900/60 hover:border-slate-700"
                  }`}
                >
                  <div className="text-xs font-bold text-white">{st.label}</div>
                  <div className="flex items-center gap-3 mt-2 text-[11px]">
                    <span className="text-emerald-300 font-semibold">
                      Acceptare: {st.acceptance_probability_pct}%
                    </span>
                    <span className="text-indigo-300 font-semibold">
                      Protecție: {st.protection_score_pct}%
                    </span>
                  </div>
                  <p className="text-[11px] text-slate-400 mt-1.5 line-clamp-2">{st.summary}</p>
                </button>
              );
            })}
          </div>

          {/* 3-Round AI-vs-AI Simulation */}
          <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-4 space-y-3">
            <div className="flex items-center gap-2 text-xs font-semibold text-slate-200">
              <Scale className="w-4 h-4 text-amber-400" />
              Simulare Negociere în 3 Runde (Consilierul Tău vs. Partea Adversă)
              {loading && <span className="text-indigo-400 animate-pulse ml-2">Se recalculează...</span>}
            </div>

            <div className="space-y-2.5">
              {result.dialogue.map((turn) => {
                const isUs = turn.speaker === "advocate";
                return (
                  <div
                    key={turn.round}
                    className={`rounded-xl p-3 text-xs border ${
                      isUs
                        ? "bg-indigo-950/30 border-indigo-500/30 mr-6"
                        : "bg-rose-950/25 border-rose-500/30 ml-6"
                    }`}
                  >
                    <div className={`font-semibold mb-1 ${isUs ? "text-indigo-300" : "text-rose-300"}`}>
                      Runda {turn.round} • {turn.speaker_label}
                    </div>
                    <p className="text-slate-200 leading-relaxed">{turn.message}</p>
                  </div>
                );
              })}
            </div>
          </div>

          {/* Ready-to-Send Email / WhatsApp Copy Box */}
          <div className="rounded-xl border border-emerald-500/30 bg-emerald-950/20 p-4 space-y-2">
            <div className="flex items-center justify-between">
              <span className="text-xs font-semibold text-emerald-300">
                Mesaj gata de trimis pe WhatsApp / Email:
              </span>
              <button
                onClick={handleCopy}
                className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-lg bg-slate-800 hover:bg-slate-700 text-xs text-white cursor-pointer"
              >
                {copied ? <Check className="w-3.5 h-3.5 text-emerald-400" /> : <Copy className="w-3.5 h-3.5" />}
                {copied ? "Copiat!" : "Copiază Mesajul"}
              </button>
            </div>
            <p className="text-xs text-slate-200 leading-relaxed bg-slate-950/70 p-3 rounded-lg border border-slate-800">
              {result.ready_to_send_message}
            </p>
          </div>
        </>
      )}
    </div>
  );
}
