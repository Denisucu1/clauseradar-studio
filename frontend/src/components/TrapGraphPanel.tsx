import { GitCompareArrows, Network, Sparkles } from "lucide-react";
import type { ClauseItem, TrapEdge } from "../types";

interface Props {
  clauses: ClauseItem[];
  trapEdges: TrapEdge[];
  onJumpToClauseCode: (code: string) => void;
  onNegotiateClause: (clause: ClauseItem) => void;
}

export function TrapGraphPanel({ clauses, trapEdges, onJumpToClauseCode, onNegotiateClause }: Props) {
  const riskyClauses = clauses.filter((c) => c.risk_level !== "safe");

  return (
    <div className="space-y-4">
      {/* Cross-Clause Trap Graph Visual Section */}
      <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-4">
        <div className="flex items-center justify-between mb-3">
          <div className="flex items-center gap-2">
            <Network className="w-4 h-4 text-rose-400" />
            <h3 className="text-sm font-semibold text-white">
              Graful Capcanelor Încrucișate ({trapEdges.length})
            </h3>
          </div>
          <span className="text-[11px] text-slate-400">Click pe un nod pentru scroll în PDF</span>
        </div>

        {trapEdges.length === 0 ? (
          <p className="text-xs text-emerald-300 bg-emerald-950/30 border border-emerald-500/30 rounded-lg p-3">
            Nu există capcane încrucișate între articole diferite în acest contract.
          </p>
        ) : (
          <div className="space-y-3">
            {trapEdges.map((edge, idx) => (
              <div
                key={idx}
                className="rounded-xl border border-rose-500/35 bg-gradient-to-r from-rose-950/40 via-slate-900 to-rose-950/30 p-3.5"
              >
                <div className="flex items-center justify-between gap-2 mb-2">
                  <div className="flex items-center gap-2">
                    <button
                      onClick={() => onJumpToClauseCode(edge.source)}
                      className="px-2.5 py-1 rounded-lg bg-rose-500/20 hover:bg-rose-500/35 border border-rose-400/40 text-rose-200 text-xs font-mono font-bold transition"
                    >
                      {edge.source}
                    </button>
                    <GitCompareArrows className="w-4 h-4 text-rose-400 animate-pulse" />
                    <button
                      onClick={() => onJumpToClauseCode(edge.target)}
                      className="px-2.5 py-1 rounded-lg bg-rose-500/20 hover:bg-rose-500/35 border border-rose-400/40 text-rose-200 text-xs font-mono font-bold transition"
                    >
                      {edge.target}
                    </button>
                  </div>
                  <span className="text-[11px] uppercase font-bold tracking-wider px-2 py-0.5 rounded bg-rose-500/20 text-rose-300">
                    Efect Multiplicator
                  </span>
                </div>
                <p className="text-xs text-slate-200 leading-relaxed">{edge.explanation}</p>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Actionable Risky Clauses List */}
      <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-4">
        <h3 className="text-sm font-semibold text-white mb-3">
          Clauze care cer renegociere ({riskyClauses.length})
        </h3>
        <div className="space-y-2.5">
          {riskyClauses.map((cl) => (
            <div
              key={cl.id}
              className="rounded-lg border border-slate-800 bg-slate-950/60 p-3 flex flex-col gap-2"
            >
              <div className="flex items-center justify-between gap-2">
                <button
                  onClick={() => onJumpToClauseCode(cl.clause_code)}
                  className="text-left text-xs font-semibold text-indigo-300 hover:text-indigo-200"
                >
                  {cl.clause_code} — {cl.title} (Pag. {cl.page_number})
                </button>
                <button
                  onClick={() => onNegotiateClause(cl)}
                  className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-lg bg-indigo-600 hover:bg-indigo-500 text-white text-xs font-medium transition shrink-0"
                >
                  <Sparkles className="w-3.5 h-3.5" />
                  Simulează Negocierea
                </button>
              </div>
              {cl.recommended_rewrite && (
                <p className="text-xs text-emerald-300/90 bg-emerald-950/25 border border-emerald-500/20 rounded p-2">
                  <span className="font-semibold">Variantă echitabilă propusă: </span>
                  {cl.recommended_rewrite}
                </p>
              )}
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
