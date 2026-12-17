import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { FaClock, FaExternalLinkAlt, FaTrash } from "react-icons/fa";
import Navbar from "../components/Navbar";
import API from "../services/api";
import { useAuth } from "../context/AuthContext";

function History() {
  const { isAuthenticated } = useAuth();
  const [plans, setPlans] = useState([]);
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const loadData = async () => {
    if (!isAuthenticated) return;
    setLoading(true);
    setError("");
    try {
      const [plansRes, histRes] = await Promise.all([
        API.get("/api/travel/plans"),
        API.get("/api/travel/history"),
      ]);
      setPlans(plansRes.data || []);
      setHistory(histRes.data || []);
    } catch (err) {
      setError(err.response?.data?.detail || "Failed to load saved travel plans.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, [isAuthenticated]);

  const handleDelete = async (planId) => {
    try {
      await API.delete(`/api/travel/plans/${planId}`);
      setPlans((prev) => prev.filter((p) => p.plan_id !== planId));
    } catch (err) {
      setError(err.response?.data?.detail || "Failed to delete plan.");
    }
  };

  return (
    <div className="min-h-screen bg-slate-950 text-white">
      <Navbar />
      <main className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-8">
        <div>
          <h1 className="text-3xl font-bold text-white">Saved Itineraries & Travel History</h1>
          <p className="text-sm text-slate-400">Stored persistently in MongoDB for your account</p>
        </div>

        {!isAuthenticated ? (
          <div className="p-8 rounded-2xl bg-slate-900 border border-slate-800 text-center space-y-4">
            <p className="text-slate-300">Please sign in to view and manage your saved travel itineraries.</p>
            <Link
              to="/auth"
              className="inline-block px-6 py-3 rounded-full bg-cyan-500 hover:bg-cyan-400 text-slate-950 font-bold text-sm"
            >
              Sign In / Register
            </Link>
          </div>
        ) : (
          <>
            {error && (
              <div className="p-3 rounded-xl bg-red-500/15 border border-red-500/40 text-red-200 text-sm">{error}</div>
            )}

            {loading ? (
              <div className="text-slate-400 text-sm">Loading saved trips...</div>
            ) : (
              <>
                <section className="space-y-4">
                  <h2 className="text-xl font-bold text-white">Saved Travel Plans ({plans.length})</h2>
                  {plans.length === 0 ? (
                    <div className="p-6 rounded-2xl bg-slate-900 border border-slate-800 text-slate-400 text-sm">
                      No saved plans yet.{" "}
                      <Link to="/plan" className="text-cyan-400 underline">
                        Plan a trip now
                      </Link>
                      .
                    </div>
                  ) : (
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                      {plans.map((p) => (
                        <div
                          key={p.plan_id}
                          className="p-5 rounded-2xl bg-slate-900 border border-slate-800 flex flex-col justify-between gap-4"
                        >
                          <div>
                            <div className="flex items-center justify-between gap-2 text-xs text-cyan-300 mb-1">
                              <span>
                                {p.preferences?.departure_date} → {p.preferences?.return_date} ({p.duration_days} days)
                              </span>
                              <span>
                                {p.budget?.currency} {p.budget?.estimated_total_cost?.toLocaleString()}
                              </span>
                            </div>
                            <h3 className="text-lg font-bold text-white">{p.trip_title}</h3>
                            <p className="text-xs text-slate-400 mt-1 line-clamp-2">{p.destination_summary?.overview}</p>
                          </div>
                          <div className="flex items-center justify-between pt-3 border-t border-slate-800">
                            <Link
                              to={`/trips/${p.plan_id}`}
                              className="text-xs font-semibold text-cyan-400 hover:text-cyan-300 flex items-center gap-1.5"
                            >
                              <FaExternalLinkAlt /> Open Full Itinerary
                            </Link>
                            <button
                              onClick={() => handleDelete(p.plan_id)}
                              className="text-xs text-red-400 hover:text-red-300 flex items-center gap-1 cursor-pointer"
                            >
                              <FaTrash /> Delete
                            </button>
                          </div>
                        </div>
                      ))}
                    </div>
                  )}
                </section>

                <section className="space-y-3">
                  <h2 className="text-xl font-bold text-white flex items-center gap-2">
                    <FaClock className="text-cyan-400 text-base" /> Recent Search History
                  </h2>
                  {history.length === 0 ? (
                    <div className="text-slate-400 text-sm">No search history recorded yet.</div>
                  ) : (
                    <div className="overflow-x-auto bg-slate-900 border border-slate-800 rounded-2xl">
                      <table className="w-full text-left text-xs">
                        <thead className="bg-slate-950 text-slate-400 uppercase">
                          <tr>
                            <th className="p-3">Destination</th>
                            <th className="p-3">Dates</th>
                            <th className="p-3">Budget</th>
                            <th className="p-3">Logged At</th>
                          </tr>
                        </thead>
                        <tbody className="divide-y divide-slate-800 text-slate-300">
                          {history.map((h) => (
                            <tr key={h.id}>
                              <td className="p-3 font-medium text-white">{h.destination}</td>
                              <td className="p-3">
                                {h.departure_date} → {h.return_date}
                              </td>
                              <td className="p-3">
                                {h.currency} {h.total_budget}
                              </td>
                              <td className="p-3 text-slate-400">
                                {h.searched_at ? new Date(h.searched_at).toLocaleString() : ""}
                              </td>
                            </tr>
                          ))}
                        </tbody>
                      </table>
                    </div>
                  )}
                </section>
              </>
            )}
          </>
        )}
      </main>
    </div>
  );
}

export default History;
