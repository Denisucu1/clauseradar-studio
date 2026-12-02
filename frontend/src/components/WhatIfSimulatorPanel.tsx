import { useEffect, useState } from "react";
import { Calculator, TrendingDown } from "lucide-react";
import { api } from "../api";
import type { FinancialTerms, WhatIfSimulationResponse } from "../types";

interface Props {
  contractId: number;
  financialTerms: FinancialTerms;
}

export function WhatIfSimulatorPanel({ contractId, financialTerms }: Props) {
  const totalMonths = Math.max(1, financialTerms.contract_months || 12);
  const [exitMonth, setExitMonth] = useState<number>(Math.min(5, totalMonths));
  const [lateDays, setLateDays] = useState<number>(10);
  const [missedRenewal, setMissedRenewal] = useState<boolean>(false);
  const [unannouncedExit, setUnannouncedExit] = useState<boolean>(false);
  const [sim, setSim] = useState<WhatIfSimulationResponse | null>(null);

  useEffect(() => {
    setExitMonth(Math.max(1, Math.floor(totalMonths / 2)));
  }, [contractId, totalMonths]);

  useEffect(() => {
    let active = true;
    api
      .simulateWhatIf(contractId, {
        exit_at_month: exitMonth,
        late_payment_days: lateDays,
        missed_renewal_window: missedRenewal,
        unannounced_exit: unannouncedExit,
      })
      .then((res) => {
        if (active) setSim(res);
      })
      .catch(() => {});
    return () => {
      active = false;
    };
  }, [contractId, exitMonth, lateDays, missedRenewal, unannouncedExit]);

  const maxCurve = Math.max(
    100,
    ...(sim?.timeline_curve.map((p) => Math.max(p.current_loss_eur, p.fair_loss_eur)) ?? [100]),
  );

  return (
    <div className="space-y-4">
      {/* Interactive Sliders */}
      <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-4 space-y-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <Calculator className="w-4 h-4 text-indigo-400" />
            <h3 className="text-sm font-semibold text-white">Simulator Financiar „What-If” (Matematică Exactă)</h3>
          </div>
          <span className="text-xs text-slate-400">
            Bazat pe {financialTerms.monthly_amount_eur} EUR/lună
          </span>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div className="bg-slate-950/60 p-3 rounded-lg border border-slate-800">
            <div className="flex justify-between text-xs mb-1.5">
              <span className="text-slate-300">Luna în care încetezi contractul:</span>
              <span className="font-bold text-indigo-300">
                Luna {exitMonth} / {totalMonths}
              </span>
            </div>
            <input
              type="range"
              min={1}
              max={totalMonths}
              value={exitMonth}
              onChange={(e) => setExitMonth(Number(e.target.value))}
              className="w-full accent-indigo-500 cursor-pointer"
            />
          </div>

          <div className="bg-slate-950/60 p-3 rounded-lg border border-slate-800">
            <div className="flex justify-between text-xs mb-1.5">
              <span className="text-slate-300">Zile de întârziere la o plată:</span>
              <span className="font-bold text-amber-300">{lateDays} zile</span>
            </div>
            <input
              type="range"
              min={0}
              max={60}
              value={lateDays}
              onChange={(e) => setLateDays(Number(e.target.value))}
              className="w-full accent-amber-500 cursor-pointer"
            />
          </div>
        </div>

        <div className="flex flex-wrap gap-4 text-xs text-slate-300">
          <label className="flex items-center gap-2 cursor-pointer">
            <input
              type="checkbox"
              checked={missedRenewal}
              onChange={(e) => setMissedRenewal(e.target.checked)}
              className="rounded accent-indigo-500"
            />
            Am ratat fereastra de 60–90 zile pentru oprirea reînnoirii automate
          </label>
          <label className="flex items-center gap-2 cursor-pointer">
            <input
              type="checkbox"
              checked={unannouncedExit}
              onChange={(e) => setUnannouncedExit(e.target.checked)}
              className="rounded accent-indigo-500"
            />
            Plecare bruscă fără preaviz de 30 zile
          </label>
        </div>
      </div>

      {/* Big Financial Verdict Cards */}
      {sim && (
        <>
          <div className="grid grid-cols-3 gap-3">
            <div className="rounded-xl border border-rose-500/35 bg-rose-950/25 p-3.5">
              <div className="text-[11px] text-rose-300 uppercase font-medium">Contract Actual</div>
              <div className="text-xl font-bold text-rose-400 mt-1">
                {sim.current_extra_loss_eur.toLocaleString("ro-RO")} €
              </div>
              <div className="text-[11px] text-slate-400 mt-0.5">pierdere suplimentară</div>
            </div>

            <div className="rounded-xl border border-slate-700 bg-slate-900/80 p-3.5">
              <div className="text-[11px] text-slate-300 uppercase font-medium">Contract Echitabil</div>
              <div className="text-xl font-bold text-slate-100 mt-1">
                {sim.fair_extra_loss_eur.toLocaleString("ro-RO")} €
              </div>
              <div className="text-[11px] text-slate-400 mt-0.5">cost rezonabil</div>
            </div>

            <div className="rounded-xl border border-emerald-500/40 bg-emerald-950/30 p-3.5">
              <div className="flex items-center gap-1 text-[11px] text-emerald-300 uppercase font-semibold">
                <TrendingDown className="w-3.5 h-3.5" />
                Bani Salvați
              </div>
              <div className="text-xl font-bold text-emerald-400 mt-1">
                {sim.money_saved_by_renegotiating_eur.toLocaleString("ro-RO")} €
              </div>
              <div className="text-[11px] text-emerald-200/70 mt-0.5">prin renegociere</div>
            </div>
          </div>

          {/* Interactive Month-by-Month Bar Chart */}
          <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-4">
            <div className="text-xs font-semibold text-slate-200 mb-3">
              Curba Pierderii în funcție de Luna Plecării (Roșu = Actual vs. Verde = Echitabil)
            </div>
            <div className="flex items-end gap-1.5 h-32 pt-2">
              {sim.timeline_curve.map((pt) => {
                const hCurr = Math.max(4, Math.round((pt.current_loss_eur / maxCurve) * 100));
                const isActive = pt.month === exitMonth;
                return (
                  <button
                    key={pt.month}
                    onClick={() => setExitMonth(pt.month)}
                    title={`Luna ${pt.month}: ${pt.current_loss_eur} EUR`}
                    className={`flex-1 flex flex-col items-center gap-1 group cursor-pointer ${
                      isActive ? "opacity-100" : "opacity-75 hover:opacity-100"
                    }`}
                  >
                    <div className="w-full h-24 flex items-end justify-center gap-0.5">
                      <div
                        style={{ height: `${hCurr}%` }}
                        className={`w-full rounded-t transition-all ${
                          isActive ? "bg-rose-400 ring-2 ring-indigo-400" : "bg-rose-500/70"
                        }`}
                      />
                    </div>
                    <span className={`text-[10px] ${isActive ? "text-indigo-300 font-bold" : "text-slate-400"}`}>
                      L{pt.month}
                    </span>
                  </button>
                );
              })}
            </div>
          </div>

          {/* Detailed Arithmetic Breakdown */}
          <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-4 space-y-2">
            <div className="text-xs font-semibold text-white">Explicația matematică a fiecărui euro:</div>
            {sim.breakdown.length === 0 ? (
              <p className="text-xs text-emerald-300">0 EUR penalități suplimentare în acest scenariu!</p>
            ) : (
              sim.breakdown.map((b, i) => (
                <div key={i} className="rounded-lg bg-slate-950/60 border border-slate-800 p-2.5 text-xs">
                  <div className="flex justify-between font-semibold">
                    <span className="text-slate-200">{b.label}</span>
                    <span className="text-rose-300">
                      {b.current_eur} € <span className="text-slate-500 font-normal">(vs {b.fair_eur} € corect)</span>
                    </span>
                  </div>
                  <p className="text-[11px] text-slate-400 mt-1">{b.explanation}</p>
                </div>
              ))
            )}
          </div>
        </>
      )}
    </div>
  );
}
