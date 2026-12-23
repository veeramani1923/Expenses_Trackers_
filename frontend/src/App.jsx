import { useEffect, useState } from "react";

const API = "http://127.0.0.1:8000/expenses";
const CATEGORIES = ["Food", "Travel", "Bills", "Other"];
const EMPTY = { title: "", amount: "", category: "Food", expense_date: "" };

async function request(url, options) {
  const res = await fetch(url, options);
  const data = await res.json();
  if (!res.ok) {
    const d = data.detail;
    throw new Error(Array.isArray(d) ? d.map((e) => `${e.loc.at(-1)}: ${e.msg}`).join(", ") : d);
  }
  return data;
}

export default function App() {
  const [expenses, setExpenses] = useState([]);
  const [totals, setTotals] = useState({});
  const [filter, setFilter] = useState("");
  const [form, setForm] = useState(EMPTY);
  const [editId, setEditId] = useState(null);
  const [error, setError] = useState("");

  async function load() {
    try {
      setExpenses(await request(filter ? `${API}?category=${filter}` : API));
      setTotals(await request(`${API}/summary`));
    } catch (e) { setError(e.message); }
  }
  useEffect(() => { load(); }, [filter]);

  function reset() { setForm(EMPTY); setEditId(null); }
  const change = (e) => setForm({ ...form, [e.target.name]: e.target.value });

  async function save(e) {
    e.preventDefault();
    setError("");
    try {
      await request(editId ? `${API}/${editId}` : API, {
        method: editId ? "PUT" : "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ ...form, amount: Number(form.amount) }),
      });
      reset();
      load();
    } catch (err) { setError(err.message); }
  }

  async function remove(id) {
    setError("");
    try {
      await request(`${API}/${id}`, { method: "DELETE" });
      if (id === editId) reset();
      load();
    } catch (err) { setError(err.message); }
  }

  return (
    <main>
      <h1>Expense Tracker</h1>
      <form onSubmit={save}>
        <input name="title" placeholder="Title" value={form.title} onChange={change} />
        <input name="amount" type="number" step="0.01" placeholder="Amount" value={form.amount} onChange={change} />
        <select name="category" value={form.category} onChange={change}>
          {CATEGORIES.map((c) => <option key={c}>{c}</option>)}
        </select>
        <input name="expense_date" type="date" value={form.expense_date} onChange={change} />
        <button>{editId ? "Update" : "Save"}</button>
        {editId && <button type="button" onClick={reset}>Cancel</button>}
      </form>
      {error && <p className="error">{error}</p>}

      <label>Category filter{" "}
        <select value={filter} onChange={(e) => setFilter(e.target.value)}>
          <option value="">All</option>
          {CATEGORIES.map((c) => <option key={c}>{c}</option>)}
        </select>
      </label>

      <table>
        <thead><tr><th>Title</th><th>Amount</th><th>Category</th><th>Date</th><th>Actions</th></tr></thead>
        <tbody>
          {expenses.map((x) => (
            <tr key={x.id}>
              <td>{x.title}</td><td>{x.amount.toFixed(2)}</td><td>{x.category}</td><td>{x.expense_date}</td>
              <td>
                <button onClick={() => { setForm({ ...x }); setEditId(x.id); }}>Edit</button>{" "}
                <button onClick={() => remove(x.id)}>Delete</button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>

      <h2>Total by category</h2>
      <ul>{Object.entries(totals).map(([c, t]) => <li key={c}>{c}: ₹{t.toFixed(2)}</li>)}</ul>
    </main>
  );
}
