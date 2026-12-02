import { AlertTriangle, CheckCircle2, FileText, ShieldAlert } from "lucide-react";
import type { ClauseItem, RiskLevel } from "../types";

interface Props {
  title: string;
  safetyScore: number;
  summary: string;
  clauses: ClauseItem[];
  selectedClauseId: number | null;
  flashedClauseId: number | null;
  onSelectClause: (clause: ClauseItem) => void;
}

const RISK_STYLES: Record<
  RiskLevel,
  { border: string; bg: string; badge: string; label: string; Icon: typeof AlertTriangle }
> = {
  critical: {
    border: "border-rose-500/50 hover:border-rose-400",
    bg: "bg-rose-950/25",
    badge: "bg-rose-500/20 text-rose-300 border border-rose-500/40",
    label: "CRITIC",
    Icon: ShieldAlert,
  },
  warning: {
    border: "border-amber-500/45 hover:border-amber-400",
    bg: "bg-amber-950/20",
    badge: "bg-amber-500/20 text-amber-300 border border-amber-500/40",
    label: "ATENȚIE",
    Icon: AlertTriangle,
  },
  safe: {
    border: "border-emerald-500/25 hover:border-emerald-400/50",
    bg: "bg-slate-900/60",
    badge: "bg-emerald-500/15 text-emerald-300 border border-emerald-500/30",
    label: "SIGUR",
    Icon: CheckCircle2,
  },
};

export function ContractViewer({
  title,
  safetyScore,
  summary,
  clauses,
  selectedClauseId,
  flashedClauseId,
  onSelectClause,
}: Props) {
  const scoreColor =
    safetyScore >= 75 ? "text-emerald-400" : safetyScore >= 45 ? "text-amber-400" : "text-rose-400";
  const ringStroke =
    safetyScore >= 75 ? "#34d399" : safetyScore >= 45 ? "#fbbf24" : "#fb7185";
  const circumference = 2 * Math.PI * 26;
  const dashOffset = circumference - (safetyScore / 100) * circumference;

  return (
    <div className="flex flex-col h-full bg-slate-900/70 border border-slate-800 rounded-2xl overflow-hidden shadow-xl">
      {/* Contract Score Header */}
      <div className="p-4 border-b border-slate-800 bg-slate-900/90 flex items-center gap-4">
        <div className="relative w-16 h-16 shrink-0 flex items-center justify-center">
          <svg className="w-16 h-16 -rotate-90" viewBox="0 0 64 64">
            <circle cx="32" cy="32" r="26" stroke="#1e293b" strokeWidth="6" fill="none" />
            <circle
              cx="32"
              cy="32"
              r="26"
              stroke={ringStroke}
              strokeWidth="6"
              strokeLinecap="round"
              fill="none"
              strokeDasharray={circumference}
              strokeDashoffset={dashOffset}
              className="transition-all duration-700"
            />
          </svg>
          <span className={`absolute text-base font-bold ${scoreColor}`}>{safetyScore}</span>
        </div>

        <div className="min-w-0 flex-1">
          <div className="flex items-center gap-2 text-xs text-indigo-400 font-medium uppercase tracking-wider">
            <FileText className="w-3.5 h-3.5" />
            Document Analizat ({clauses.length} articole)
          </div>
          <h2 className="text-base font-semibold text-white truncate mt-0.5">{title}</h2>
          <p className="text-xs text-slate-400 mt-1 line-clamp-2">{summary}</p>
        </div>
      </div>

      {/* Scrollable Color-Coded Clause Cards */}
      <div className="flex-1 overflow-y-auto p-4 space-y-3">
        {clauses.map((cl) => {
          const st = RISK_STYLES[cl.risk_level] || RISK_STYLES.safe;
          const Icon = st.Icon;
          const isSelected = selectedClauseId === cl.id;
          const isFlashed = flashedClauseId === cl.id;

          return (
            <div
              key={cl.id}
              id={`clause-card-${cl.id}`}
              onClick={() => onSelectClause(cl)}
              className={`cursor-pointer rounded-xl border p-4 transition-all ${st.border} ${st.bg} ${
                isSelected ? "ring-2 ring-indigo-500 shadow-lg shadow-indigo-500/10" : ""
              } ${isFlashed ? "clause-flash" : ""}`}
            >
              <div className="flex items-center justify-between gap-2 mb-2">
                <div className="flex items-center gap-2 min-w-0">
                  <span className="px-2 py-0.5 rounded-md bg-slate-800 text-slate-200 text-xs font-mono font-semibold">
                    {cl.clause_code}
                  </span>
                  <span className="text-sm font-semibold text-slate-100 truncate">{cl.title}</span>
                </div>
                <div className="flex items-center gap-2 shrink-0">
                  <span className="text-[11px] text-slate-400">Pag. {cl.page_number}</span>
                  <span className={`inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[11px] font-semibold ${st.badge}`}>
                    <Icon className="w-3 h-3" />
                    {st.label}
                  </span>
                </div>
              </div>

              <p className="text-xs text-slate-300 leading-relaxed whitespace-pre-line">{cl.original_text}</p>

              {cl.risk_level !== "safe" && (
                <div className="mt-3 pt-2.5 border-t border-slate-800/80 space-y-1.5">
                  <p className="text-xs text-amber-200/90">
                    <span className="font-semibold text-white">În română simplă: </span>
                    {cl.plain_explanation}
                  </p>
                  {cl.estimated_exposure_eur > 0 && (
                    <p className="text-[11px] text-rose-300 font-medium">
                      Expunere estimată pe această clauză: ~{cl.estimated_exposure_eur.toLocaleString("ro-RO")} EUR
                    </p>
                  )}
                </div>
              )}
            </div>
          );
        })}
      </div>
    </div>
  );
}
