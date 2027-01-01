import { useEffect, useState } from "react";
import * as api from "./api";

const CATEGORIES = ["Food", "Travel", "Bills", "Other"];
const COLORS = { OK: "#2f9e44", WARNING: "#e8890c", EXCEEDED: "#e03131" };

export default function Budgets({ refresh }) {
  const [month, setMonth] = useState(new Date().toISOString().slice(0, 7));
  const [category, setCategory] = useState("Food");
  const [limit, setLimit] = useState("");
  const [status, setStatus] = useState([]);
  const [error, setError] = useState("");

  async function run(action) {
    setError("");
    try {
      await action();
    } catch (err) {
      setError(err.message);
    }
  }

  const load = async () => setStatus(await api.getBudgetStatus(month));

  useEffect(() => {
    if (month) run(load);
  }, [month, refresh]);

  function handleSubmit(e) {
    e.preventDefault();
    run(async () => {
      const body = { category, month, limit_amount: Number(limit) };
        // Update if the budget already exists, otherwise create it
      const old = (await api.getBudgets(month)).find((b) => b.category === category);
      if (old) await api.updateBudget(old.id, body);
      else await api.addBudget(body);
      setLimit("");
      await load();
    });
  }

  return (
    <div className="box">
      <h2>Budgets</h2>
      <form className="row" onSubmit={handleSubmit}>
        <input type="month" value={month} onChange={(e) => setMonth(e.target.value)} required />
        <select value={category} onChange={(e) => setCategory(e.target.value)}>
          {CATEGORIES.map((c) => <option key={c}>{c}</option>)}
        </select>
        <input type="number" min="0.01" step="0.01" placeholder="Limit" value={limit}
               onChange={(e) => setLimit(e.target.value)} required />
        <button>Set budget</button>
        <button type="button" className="plain" onClick={() => run(() => api.exportCsv(month))}>
          Export CSV
        </button>
      </form>

      {error && <p className="error">{error}</p>}
      {status.length === 0 && <p>No budgets for this month.</p>}

      {status.map((s) => (
        <div key={s.category}>
          <p>
            {s.category}: ₹{s.spent} / ₹{s.limit} (remaining ₹{s.remaining}){" "}
            <b style={{ color: COLORS[s.status] }}>{s.status}</b>
          </p>
          <progress max={s.limit} value={Math.min(s.spent, s.limit)}
                    style={{ width: "100%", accentColor: COLORS[s.status] }} />
        </div>
      ))}
    </div>
  );
}