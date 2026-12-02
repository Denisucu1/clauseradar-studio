import { useEffect, useState } from "react";
import { GitCompare, ShieldAlert } from "lucide-react";
import { api } from "../api";
import type { CompareVersionsResponse } from "../types";

export function DiffComparePanel() {
  const [textA, setTextA] = useState("");
  const [textB, setTextB] = useState("");
  const [diff, setDiff] = useState<CompareVersionsResponse | null>(null);
  const [loading, setLoading] = useState(false);

  const loadAndRunDemoPair = async () => {
    setLoading(true);
    try {
      const pair = await api.getDemoDiffPair();
      setTextA(pair.version_a_text);
      setTextB(pair.version_b_text);
      const res = await api.compareVersions({ use_demo_pair: true });
      setDiff(res);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadAndRunDemoPair();
  }, []);

  const handleCustomCompare = async () => {
    if (!textA.trim() || !textB.trim()) return;
    setLoading(true);
    try {
      const res = await api.compareVersions({ version_a_text: textA, version_b_text: textB });
      setDiff(res);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-4">
      <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-4 space-y-3">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div className="flex items-center gap-2">
            <GitCompare className="w-4 h-4 text-amber-400" />
            <h3 className="text-sm font-semibold text-white">
              Comparator „Anti-Șmecherii” (Versiunea 1 vs. Versiunea 2)
            </h3>
          </div>
          <button
            onClick={loadAndRunDemoPair}
            className="text-xs px-3 py-1 rounded-lg bg-slate-800 hover:bg-slate-700 text-indigo-300 cursor-pointer"
          >
            Reîncarcă Perechea Demo (v1 promisă vs. v2 cu țepe)
          </button>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
          <div>
            <label className="block text-[11px] text-emerald-300 font-semibold mb-1">
              Versiunea 1 (Inițială / Promisă)
            </label>
            <textarea
              value={textA}
              onChange={(e) => setTextA(e.target.value)}
              rows={5}
              className="w-full bg-slate-950 border border-slate-800 rounded-lg p-2.5 text-xs text-slate-300 font-mono"
            />
          </div>
          <div>
            <label className="block text-[11px] text-rose-300 font-semibold mb-1">
              Versiunea 2 (Retrimisă la semnat)
            </label>
            <textarea
              value={textB}
              onChange={(e) => setTextB(e.target.value)}
              rows={5}
              className="w-full bg-slate-950 border border-slate-800 rounded-lg p-2.5 text-xs text-slate-300 font-mono"
            />
          </div>
        </div>

        <button
          onClick={handleCustomCompare}
          disabled={loading}
          className="px-4 py-1.5 rounded-lg bg-indigo-600 hover:bg-indigo-500 text-white text-xs font-semibold cursor-pointer"
        >
          {loading ? "Se compară..." : "Compară cele 2 versiuni"}
        </button>
      </div>

      {diff && (
        <div className="space-y-3">
          <div className="rounded-xl border border-rose-500/40 bg-rose-950/25 p-4 flex flex-wrap items-center justify-between gap-3">
            <div className="space-y-1 flex-1">
              <div className="flex items-center gap-1.5 text-xs font-bold text-rose-300 uppercase">
                <ShieldAlert className="w-4 h-4" />
                {diff.sneaky_traps_count} Capcane Strecurate Detectate!
              </div>
              <p className="text-xs text-slate-200">{diff.verdict}</p>
            </div>
            <div className="text-right">
              <div className="text-xs text-slate-400">Scor Siguranță</div>
              <div className="text-lg font-bold">
                <span className="text-emerald-400">{diff.safety_score_v1}</span>
                <span className="text-slate-500 mx-1.5">→</span>
                <span className="text-rose-400">{diff.safety_score_v2}</span>
              </div>
            </div>
          </div>

          {diff.changes.map((ch, idx) => (
            <div key={idx} className="rounded-xl border border-slate-800 bg-slate-900/75 p-3.5 space-y-2">
              <div className="flex items-center justify-between">
                <span className="text-xs font-bold text-white">
                  {ch.clause_code} — {ch.title}
                </span>
                <span
                  className={`text-[11px] px-2 py-0.5 rounded font-semibold ${
                    ch.impact === "sneaky_trap"
                      ? "bg-rose-500/20 text-rose-300"
                      : ch.impact === "improved"
                        ? "bg-emerald-500/20 text-emerald-300"
                        : "bg-slate-800 text-slate-300"
                  }`}
                >
                  {ch.old_risk.toUpperCase()} → {ch.new_risk.toUpperCase()}
                </span>
              </div>
              <p className="text-xs text-amber-200">{ch.explanation}</p>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-2 text-[11px]">
                {ch.old_text && (
                  <div className="bg-slate-950/80 border border-slate-800 rounded p-2 text-slate-400 line-through">
                    {ch.old_text}
                  </div>
                )}
                {ch.new_text && (
                  <div className="bg-rose-950/20 border border-rose-500/30 rounded p-2 text-rose-200">
                    {ch.new_text}
                  </div>
                )}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
