import { useEffect, useState } from "react";
import * as api from "./api";
import Budgets from "./Budgets";

// Must match the Category values in the backend schemas exactly
const CATEGORIES = ["Food", "Travel", "Bills", "Other"];
const EMPTY = { title: "", amount: "", category: CATEGORIES[0], expense_date: "" };
const LIMIT = 10;
const COLUMNS = [
  ["expense_date", "Date"],
  ["title", "Title"],
  ["category", "Category"],
  ["amount", "Amount"],
];

export default function App() {
  const [user, setUser] = useState(null);
  const [isRegister, setIsRegister] = useState(false);
  const [auth, setAuth] = useState({ name: "", email: "", password: "" });
  const [expenses, setExpenses] = useState([]);
  const [summary, setSummary] = useState({});
  const [filter, setFilter] = useState("");
  const [search, setSearch] = useState("");
  const [sortBy, setSortBy] = useState("expense_date");
  const [order, setOrder] = useState("desc");
  const [page, setPage] = useState(1);
  const [count, setCount] = useState(0);
  const [form, setForm] = useState(EMPTY);
  const [editId, setEditId] = useState(null);
  const [error, setError] = useState("");
  const [warning, setWarning] = useState("");

    // Handle errors in one place
  async function run(action) {
    setError("");
    try {
      await action();
    } catch (err) {
      setError(err.message);
      if (!localStorage.getItem("token")) setUser(null);
    }
  }

  async function load() {
    const data = await api.getExpenses({
      category: filter, search, sort_by: sortBy, order, page, limit: LIMIT,
    });
    // If the last page becomes empty after a delete, go to the previous page
    if (data.items.length === 0 && page > 1) {
      setPage(page - 1);
      return;
    }
    setExpenses(data.items);
    setCount(data.total);
    setSummary(await api.getSummary());
  }

  useEffect(() => {
    if (localStorage.getItem("token")) run(async () => setUser(await api.getMe()));
  }, []);

  useEffect(() => {
    if (user) run(load);
  }, [user, filter, search, sortBy, order, page]);

  function handleAuth(e) {
    e.preventDefault();
    run(async () => {
      if (isRegister) await api.register(auth);
      await api.login(auth.email, auth.password);
      setUser(await api.getMe());
      setAuth({ name: "", email: "", password: "" });
    });
  }

    function handleSave(e) {
    e.preventDefault();
    setWarning("");
    run(async () => {
      const body = { ...form, amount: Number(form.amount) };
      const saved = editId
        ? await api.updateExpense(editId, body)
        : await api.addExpense(body);
      setWarning(saved.warning || "");
      setForm(EMPTY);
      setEditId(null);
      await load();
    });
  }

    function handleDelete(id) {
    if (!window.confirm("Delete this expense?")) return;
    setWarning("");
    run(async () => {
      await api.deleteExpense(id);
      if (id === editId) {
        setEditId(null);
        setForm(EMPTY);
      }
      await load();
    });
  }

  function handleSort(column) {
    if (column === sortBy) {
      setOrder(order === "asc" ? "desc" : "asc");
    } else {
      setSortBy(column);
      setOrder("asc");
    }
    setPage(1);
  }

  function startEdit({ id, title, amount, category, expense_date }) {
    setEditId(id);
    setForm({ title, amount, category, expense_date });
  }

   function handleLogout() {
    api.logout();
    setUser(null);
    setWarning("");
    setExpenses([]);
    setSummary({});
    setForm(EMPTY);
    setEditId(null);
    setFilter("");
    setSearch("");
    setPage(1);
  }

  const bind = (state, setState, key) => ({
    value: state[key],
    onChange: (e) => setState({ ...state, [key]: e.target.value }),
    required: true,
  });

  const total = Object.values(summary).reduce((a, b) => a + b, 0);
  const totalPages = Math.max(1, Math.ceil(count / LIMIT));

  if (!user) {
    return (
      <div className="wrap">
        <h1>Expense Tracker</h1>
        <form className="box row" onSubmit={handleAuth}>
          {isRegister && <input placeholder="Name" {...bind(auth, setAuth, "name")} />}
          <input type="email" placeholder="Email" {...bind(auth, setAuth, "email")} />
          <input type="password" placeholder="Password" {...bind(auth, setAuth, "password")} />
          <button>{isRegister ? "Create account" : "Log in"}</button>
        </form>
        <button className="plain" onClick={() => { setIsRegister(!isRegister); setError(""); }}>
          {isRegister ? "I already have an account" : "Create a new account"}
        </button>
        {error && <p className="error">{error}</p>}
      </div>
    );
  }

  return (
    <div className="wrap">
      <div className="head">
        <h1> Expense Tracker</h1>
        <button className="plain" onClick={handleLogout}>Log out</button>
      </div>

      <div className="box">
        <p className="total">₹{total.toFixed(2)}</p>
        <div className="row">
          {Object.entries(summary).map(([name, value]) => (
            <span key={name}>{name}: ₹{value}</span>
          ))}
        </div>
      </div>

      <form className="box row" onSubmit={handleSave}>
        <input placeholder="Title" {...bind(form, setForm, "title")} />
        <input type="number" min="0.01" step="0.01" placeholder="Amount" {...bind(form, setForm, "amount")} />
        <select {...bind(form, setForm, "category")}>
          {CATEGORIES.map((c) => <option key={c}>{c}</option>)}
        </select>
        <input type="date" {...bind(form, setForm, "expense_date")} />
        <button>{editId ? "Save changes" : "Add expense"}</button>
        {editId && (
          <button type="button" className="plain" onClick={() => { setEditId(null); setForm(EMPTY); }}>
            Cancel
          </button>
        )}
      </form>

      {error && <p className="error">{error}</p>}
      {warning && <p role="alert" style={{ color: "#d97706", fontWeight: "bold" }}>{warning}</p>}
      <Budgets refresh={summary} />
      <div className="row">
        <input
          placeholder="Search title"
          value={search}
          onChange={(e) => { setSearch(e.target.value); setPage(1); }}
        />
        <select value={filter} onChange={(e) => { setFilter(e.target.value); setPage(1); }}>
          <option value="">All categories</option>
          {CATEGORIES.map((c) => <option key={c}>{c}</option>)}
        </select>
      </div>

      <div className="box scroll">
        {expenses.length === 0 ? (
          <p>No expenses found.</p>
        ) : (
          <table>
            <thead>
              <tr>
                {COLUMNS.map(([key, label]) => (
                  <th key={key}>
                    <button className="plain" onClick={() => handleSort(key)}>
                      {label} {sortBy === key && (order === "asc" ? "▲" : "▼")}
                    </button>
                  </th>
                ))}
                <th></th>
              </tr>
            </thead>
            <tbody>
              {expenses.map((x) => (
                <tr key={x.id}>
                  <td>{x.expense_date}</td>
                  <td>{x.title}</td>
                  <td>{x.category}</td>
                  <td>₹{x.amount}</td>
                  <td>
                    <button className="plain" onClick={() => startEdit(x)}>Edit</button>{" "}
                    <button className="plain" onClick={() => handleDelete(x.id)}>Delete</button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>

      <div className="row">
        <button disabled={page <= 1} onClick={() => setPage(page - 1)}>Previous</button>
        <span>Page {page} of {totalPages}</span>
        <button disabled={page >= totalPages} onClick={() => setPage(page + 1)}>Next</button>
      </div>
    </div>
  );
}