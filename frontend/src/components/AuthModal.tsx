import { useState } from "react";
import { Lock, X } from "lucide-react";
import { api } from "../api";
import type { UserProfile } from "../types";

interface Props {
  onClose: () => void;
  onAuthenticated: (user: UserProfile) => void;
}

export function AuthModal({ onClose, onAuthenticated }: Props) {
  const [mode, setMode] = useState<"login" | "register">("register");
  const [email, setEmail] = useState("");
  const [fullName, setFullName] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      const res =
        mode === "register"
          ? await api.register(email, fullName, password)
          : await api.login(email, password);
      localStorage.setItem("clauseradar_token", res.access_token);
      localStorage.setItem("clauseradar_user", JSON.stringify(res.user));
      onAuthenticated(res.user);
      onClose();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Autentificare eșuată");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 bg-black/70 backdrop-blur-sm flex items-center justify-center p-4">
      <div className="w-full max-w-md rounded-2xl border border-slate-800 bg-slate-900 p-6 shadow-2xl space-y-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2 text-white font-semibold">
            <Lock className="w-4 h-4 text-indigo-400" />
            {mode === "register" ? "Creează Cont (Bcrypt + JWT)" : "Autentificare"}
          </div>
          <button onClick={onClose} className="text-slate-400 hover:text-white cursor-pointer">
            <X className="w-4 h-4" />
          </button>
        </div>

        <form onSubmit={handleSubmit} className="space-y-3">
          {mode === "register" && (
            <input
              type="text"
              required
              placeholder="Nume complet (ex. Denis)"
              value={fullName}
              onChange={(e) => setFullName(e.target.value)}
              className="w-full bg-slate-950 border border-slate-700 rounded-xl px-3.5 py-2 text-sm text-white"
            />
          )}
          <input
            type="email"
            required
            placeholder="Email (ex. denis@exemplu.ro)"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            className="w-full bg-slate-950 border border-slate-700 rounded-xl px-3.5 py-2 text-sm text-white"
          />
          <input
            type="password"
            required
            minLength={6}
            placeholder="Parolă (minim 6 caractere)"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            className="w-full bg-slate-950 border border-slate-700 rounded-xl px-3.5 py-2 text-sm text-white"
          />

          {error && <p className="text-xs text-rose-400">{error}</p>}

          <button
            type="submit"
            disabled={loading}
            className="w-full py-2.5 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-white text-sm font-semibold cursor-pointer"
          >
            {loading ? "Se procesează..." : mode === "register" ? "Înregistrare" : "Intră în cont"}
          </button>
        </form>

        <div className="text-center text-xs text-slate-400">
          {mode === "register" ? "Ai deja cont? " : "Nu ai cont încă? "}
          <button
            onClick={() => setMode(mode === "register" ? "login" : "register")}
            className="text-indigo-400 hover:underline font-medium cursor-pointer"
          >
            {mode === "register" ? "Autentifică-te" : "Creează unul acum"}
          </button>
        </div>
      </div>
    </div>
  );
}
