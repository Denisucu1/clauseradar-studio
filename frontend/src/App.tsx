import { useEffect, useRef, useState } from "react";
import {
  BookOpenCheck,
  Calculator,
  FileUp,
  GitCompare,
  LogOut,
  Network,
  ShieldCheck,
  Swords,
  UserCheck,
} from "lucide-react";
import { api } from "./api";
import { AuthModal } from "./components/AuthModal";
import { ContractViewer } from "./components/ContractViewer";
import { DiffComparePanel } from "./components/DiffComparePanel";
import { NegotiationPanel } from "./components/NegotiationPanel";
import { RagChatPanel } from "./components/RagChatPanel";
import { TrapGraphPanel } from "./components/TrapGraphPanel";
import { WhatIfSimulatorPanel } from "./components/WhatIfSimulatorPanel";
import type { CitationItem, ClauseItem, ContractDetail, SampleContract, UserProfile } from "./types";

type ActiveTab = "traps" | "simulator" | "negotiation" | "rag" | "diff";

export default function App() {
  const [samples, setSamples] = useState<SampleContract[]>([]);
  const [activeSampleId, setActiveSampleId] = useState<string>("chirie_capcane_ro");
  const [contract, setContract] = useState<ContractDetail | null>(null);
  const [selectedClause, setSelectedClause] = useState<ClauseItem | null>(null);
  const [flashedClauseId, setFlashedClauseId] = useState<number | null>(null);
  const [activeTab, setActiveTab] = useState<ActiveTab>("traps");
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string>("");

  const [user, setUser] = useState<UserProfile | null>(() => {
    const saved = localStorage.getItem("clauseradar_user");
    return saved ? (JSON.parse(saved) as UserProfile) : null;
  });
  const [showAuth, setShowAuth] = useState(false);
  const fileInputRef = useRef<HTMLInputElement | null>(null);

  const loadSampleContract = async (sampleId: string) => {
    setLoading(true);
    setError("");
    try {
      setActiveSampleId(sampleId);
      const analyzed = await api.analyzeSampleOrText({ sample_id: sampleId });
      setContract(analyzed);
      const firstRisky = analyzed.clauses.find((c) => c.risk_level !== "safe") || analyzed.clauses[0] || null;
      setSelectedClause(firstRisky);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Nu am putut încărca contractul demo.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    api.getSamples().then(setSamples).catch(() => {});
    loadSampleContract("chirie_capcane_ro");
  }, []);

  const handleUploadPdf = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setLoading(true);
    setError("");
    try {
      setActiveSampleId("");
      const analyzed = await api.uploadPdf(file);
      setContract(analyzed);
      setSelectedClause(analyzed.clauses.find((c) => c.risk_level !== "safe") || analyzed.clauses[0] || null);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Eroare la citirea PDF-ului.");
    } finally {
      setLoading(false);
      e.target.value = "";
    }
  };

  const scrollToClause = (clause: ClauseItem) => {
    setSelectedClause(clause);
    setFlashedClauseId(clause.id);
    const el = document.getElementById(`clause-card-${clause.id}`);
    el?.scrollIntoView({ behavior: "smooth", block: "center" });
    setTimeout(() => setFlashedClauseId(null), 2300);
  };

  const jumpByCode = (code: string) => {
    if (!contract) return;
    const found = contract.clauses.find((c) => c.clause_code === code);
    if (found) scrollToClause(found);
  };

  const jumpByCitation = (cit: CitationItem) => {
    if (!contract) return;
    const found = contract.clauses.find((c) => c.id === cit.clause_id);
    if (found) scrollToClause(found);
  };

  const handleLogout = () => {
    localStorage.removeItem("clauseradar_token");
    localStorage.removeItem("clauseradar_user");
    setUser(null);
  };

  const TABS: Array<{ id: ActiveTab; label: string; Icon: typeof Network }> = [
    { id: "traps", label: "Graf Capcane", Icon: Network },
    { id: "simulator", label: "Simulator Financiar", Icon: Calculator },
    { id: "negotiation", label: "Arena Negociere", Icon: Swords },
    { id: "rag", label: "Întreabă (RAG)", Icon: BookOpenCheck },
    { id: "diff", label: "Diff v1 vs v2", Icon: GitCompare },
  ];

  return (
    <div className="min-h-screen flex flex-col bg-slate-950 text-slate-100">
      {/* Top Studio Navbar */}
      <header className="border-b border-slate-800/90 bg-slate-900/85 backdrop-blur sticky top-0 z-30">
        <div className="max-w-[1600px] mx-auto px-4 py-3 flex flex-wrap items-center justify-between gap-3">
          <div className="flex items-center gap-2.5">
            <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-indigo-500 to-violet-600 flex items-center justify-center shadow-lg shadow-indigo-500/20">
              <ShieldCheck className="w-5 h-5 text-white" />
            </div>
            <div>
              <h1 className="text-base font-bold tracking-tight text-white">ClauseRadar Studio</h1>
              <p className="text-[11px] text-slate-400">
                FinTech & LegalTech • Graf Capcane, Simulator What-If & Negociere AI
              </p>
            </div>
          </div>

          {/* 1-Click Sample Switcher + Real PDF Upload + Auth */}
          <div className="flex flex-wrap items-center gap-2">
            {samples.map((s) => (
              <button
                key={s.id}
                onClick={() => loadSampleContract(s.id)}
                className={`px-3 py-1.5 rounded-lg text-xs font-medium transition cursor-pointer ${
                  activeSampleId === s.id
                    ? "bg-indigo-600 text-white shadow shadow-indigo-500/25"
                    : "bg-slate-800/90 hover:bg-slate-800 text-slate-300"
                }`}
              >
                {s.contract_type === "rental"
                  ? "🏠 Demo Chirie"
                  : s.contract_type === "freelance_b2b"
                    ? "💻 Demo IT B2B"
                    : "☁️ Demo Cloud SaaS"}
              </button>
            ))}

            <input
              ref={fileInputRef}
              type="file"
              accept=".pdf"
              onChange={handleUploadPdf}
              className="hidden"
            />
            <button
              onClick={() => fileInputRef.current?.click()}
              className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-emerald-600 hover:bg-emerald-500 text-white text-xs font-semibold transition cursor-pointer"
            >
              <FileUp className="w-3.5 h-3.5" />
              Încarcă PDF
            </button>

            {user ? (
              <div className="flex items-center gap-2 pl-2 border-l border-slate-800 text-xs">
                <span className="text-slate-300 font-medium">{user.full_name}</span>
                <button
                  onClick={handleLogout}
                  title="Ieșire din cont"
                  className="p-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-300 cursor-pointer"
                >
                  <LogOut className="w-3.5 h-3.5" />
                </button>
              </div>
            ) : (
              <button
                onClick={() => setShowAuth(true)}
                className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg border border-slate-700 hover:border-indigo-500 text-xs text-slate-200 cursor-pointer"
              >
                <UserCheck className="w-3.5 h-3.5 text-indigo-400" />
                Cont / JWT
              </button>
            )}
          </div>
        </div>
      </header>

      {error && (
        <div className="max-w-[1600px] w-full mx-auto px-4 pt-3">
          <div className="rounded-xl bg-rose-950/50 border border-rose-500/40 px-4 py-2.5 text-xs text-rose-200">
            {error}
          </div>
        </div>
      )}

      {/* Main Split-Screen Studio Workspace */}
      <main className="flex-1 max-w-[1600px] w-full mx-auto p-4 grid grid-cols-1 lg:grid-cols-12 gap-4">
        {/* LEFT PANE: Color-Coded Contract Viewer */}
        <section className="lg:col-span-5 lg:h-[calc(100vh-96px)]">
          {loading || !contract ? (
            <div className="h-96 rounded-2xl border border-slate-800 bg-slate-900/50 flex items-center justify-center text-sm text-slate-400 animate-pulse">
              Se analizează clauzele și graful de risc...
            </div>
          ) : (
            <ContractViewer
              title={contract.title}
              safetyScore={contract.safety_score}
              summary={contract.summary}
              clauses={contract.clauses}
              selectedClauseId={selectedClause?.id ?? null}
              flashedClauseId={flashedClauseId}
              onSelectClause={(cl) => setSelectedClause(cl)}
            />
          )}
        </section>

        {/* RIGHT PANE: Interactive Intelligence Tabs */}
        <section className="lg:col-span-7 flex flex-col gap-3 lg:h-[calc(100vh-96px)] overflow-y-auto pr-1">
          <div className="flex flex-wrap gap-1.5 bg-slate-900/80 border border-slate-800 p-1.5 rounded-xl sticky top-0 z-10 backdrop-blur">
            {TABS.map(({ id, label, Icon }) => {
              const active = activeTab === id;
              return (
                <button
                  key={id}
                  onClick={() => setActiveTab(id)}
                  className={`flex-1 min-w-[125px] inline-flex items-center justify-center gap-1.5 px-3 py-2 rounded-lg text-xs font-semibold transition cursor-pointer ${
                    active
                      ? "bg-indigo-600 text-white shadow"
                      : "text-slate-300 hover:bg-slate-800/80 hover:text-white"
                  }`}
                >
                  <Icon className="w-3.5 h-3.5" />
                  {label}
                </button>
              );
            })}
          </div>

          {contract && activeTab === "traps" && (
            <TrapGraphPanel
              clauses={contract.clauses}
              trapEdges={contract.trap_edges}
              onJumpToClauseCode={jumpByCode}
              onNegotiateClause={(cl) => {
                scrollToClause(cl);
                setActiveTab("negotiation");
              }}
            />
          )}

          {contract && activeTab === "simulator" && (
            <WhatIfSimulatorPanel contractId={contract.id} financialTerms={contract.financial_terms} />
          )}

          {contract && activeTab === "negotiation" && (
            <NegotiationPanel
              contractId={contract.id}
              clauses={contract.clauses}
              activeClause={selectedClause}
              onSelectClause={scrollToClause}
            />
          )}

          {contract && activeTab === "rag" && (
            <RagChatPanel contractId={contract.id} onJumpToCitation={jumpByCitation} />
          )}

          {activeTab === "diff" && <DiffComparePanel />}
        </section>
      </main>

      {showAuth && <AuthModal onClose={() => setShowAuth(false)} onAuthenticated={setUser} />}
    </div>
  );
}
