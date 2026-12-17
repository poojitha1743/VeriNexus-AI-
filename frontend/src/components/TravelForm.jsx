import { useState } from "react";
import { FaCalendarAlt, FaPlane, FaUsers, FaWallet } from "react-icons/fa";

const INTEREST_OPTIONS = [
  "Adventure",
  "Nature",
  "Historical Places",
  "Beaches",
  "Food",
  "Art & Culture",
  "Shopping",
  "Nightlife",
];

function formatDateOffset(daysFromNow) {
  const dt = new Date();
  dt.setDate(dt.getDate() + daysFromNow);
  return dt.toISOString().split("T")[0];
}

function TravelForm({ initialDestination = "", onSubmit, loading }) {
  const [form, setForm] = useState({
    starting_location: "Mumbai",
    destination: initialDestination || "Jaipur",
    departure_date: formatDateOffset(3),
    return_date: formatDateOffset(6),
    travelers: 2,
    total_budget: 900,
    currency: "USD",
    travel_style: "Balanced",
    interests: ["Historical Places", "Food", "Nature"],
    preferred_transportation: "Any",
    notes: "",
  });
  const [error, setError] = useState("");

  const toggleInterest = (item) => {
    setForm((prev) => {
      const exists = prev.interests.includes(item);
      return {
        ...prev,
        interests: exists ? prev.interests.filter((x) => x !== item) : [...prev.interests, item],
      };
    });
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    setError("");
    if (!form.destination.trim()) {
      setError("Please enter a destination or preferred destination type.");
      return;
    }
    if (form.return_date < form.departure_date) {
      setError("Return date must be on or after departure date.");
      return;
    }
    const dep = new Date(form.departure_date);
    const ret = new Date(form.return_date);
    const diffDays = Math.round((ret - dep) / (1000 * 60 * 60 * 24)) + 1;
    if (diffDays > 21) {
      setError("Trip duration cannot exceed 21 days.");
      return;
    }
    if (Number(form.total_budget) <= 0) {
      setError("Total budget must be greater than zero.");
      return;
    }
    onSubmit({
      ...form,
      travelers: Number(form.travelers),
      total_budget: Number(form.total_budget),
    });
  };

  return (
    <form onSubmit={handleSubmit} className="bg-slate-900/90 border border-slate-800 rounded-2xl p-6 shadow-xl space-y-5">
      <div className="flex items-center justify-between border-b border-slate-800 pb-3">
        <div>
          <h2 className="text-xl font-bold text-white">Trip Preferences</h2>
          <p className="text-xs text-slate-400">Configure your trip so the 7-agent system can plan & validate it</p>
        </div>
      </div>

      {error && (
        <div className="p-3 rounded-xl bg-red-500/15 border border-red-500/40 text-red-300 text-sm">{error}</div>
      )}

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <div>
          <label className="block text-xs font-semibold text-slate-300 uppercase mb-1.5">Starting Location</label>
          <input
            type="text"
            value={form.starting_location}
            onChange={(e) => setForm({ ...form, starting_location: e.target.value })}
            placeholder="e.g., Mumbai, New York, London (optional)"
            className="w-full px-3.5 py-2.5 rounded-xl bg-slate-950 border border-slate-700 text-white text-sm focus:outline-none focus:border-cyan-400"
          />
        </div>
        <div>
          <label className="block text-xs font-semibold text-slate-300 uppercase mb-1.5">Destination *</label>
          <input
            type="text"
            required
            value={form.destination}
            onChange={(e) => setForm({ ...form, destination: e.target.value })}
            placeholder="e.g., Jaipur, Tokyo, Paris, Goa"
            className="w-full px-3.5 py-2.5 rounded-xl bg-slate-950 border border-slate-700 text-white text-sm focus:outline-none focus:border-cyan-400"
          />
        </div>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <div>
          <label className="block text-xs font-semibold text-slate-300 uppercase mb-1.5 flex items-center gap-1.5">
            <FaCalendarAlt className="text-cyan-400" /> Departure *
          </label>
          <input
            type="date"
            required
            value={form.departure_date}
            onChange={(e) => setForm({ ...form, departure_date: e.target.value })}
            className="w-full px-3.5 py-2.5 rounded-xl bg-slate-950 border border-slate-700 text-white text-sm focus:outline-none focus:border-cyan-400"
          />
        </div>
        <div>
          <label className="block text-xs font-semibold text-slate-300 uppercase mb-1.5 flex items-center gap-1.5">
            <FaCalendarAlt className="text-cyan-400" /> Return *
          </label>
          <input
            type="date"
            required
            value={form.return_date}
            onChange={(e) => setForm({ ...form, return_date: e.target.value })}
            className="w-full px-3.5 py-2.5 rounded-xl bg-slate-950 border border-slate-700 text-white text-sm focus:outline-none focus:border-cyan-400"
          />
        </div>
        <div>
          <label className="block text-xs font-semibold text-slate-300 uppercase mb-1.5 flex items-center gap-1.5">
            <FaUsers className="text-cyan-400" /> Travelers
          </label>
          <input
            type="number"
            min="1"
            max="20"
            value={form.travelers}
            onChange={(e) => setForm({ ...form, travelers: e.target.value })}
            className="w-full px-3.5 py-2.5 rounded-xl bg-slate-950 border border-slate-700 text-white text-sm focus:outline-none focus:border-cyan-400"
          />
        </div>
        <div>
          <label className="block text-xs font-semibold text-slate-300 uppercase mb-1.5 flex items-center gap-1.5">
            <FaWallet className="text-cyan-400" /> Total Budget
          </label>
          <div className="flex gap-2">
            <select
              value={form.currency}
              onChange={(e) => setForm({ ...form, currency: e.target.value })}
              className="px-2.5 py-2.5 rounded-xl bg-slate-950 border border-slate-700 text-white text-sm focus:outline-none focus:border-cyan-400"
            >
              <option value="USD">USD</option>
              <option value="INR">INR</option>
              <option value="EUR">EUR</option>
              <option value="GBP">GBP</option>
            </select>
            <input
              type="number"
              min="1"
              value={form.total_budget}
              onChange={(e) => setForm({ ...form, total_budget: e.target.value })}
              className="w-full px-3 py-2.5 rounded-xl bg-slate-950 border border-slate-700 text-white text-sm focus:outline-none focus:border-cyan-400"
            />
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <div>
          <label className="block text-xs font-semibold text-slate-300 uppercase mb-1.5">Travel Style</label>
          <select
            value={form.travel_style}
            onChange={(e) => setForm({ ...form, travel_style: e.target.value })}
            className="w-full px-3.5 py-2.5 rounded-xl bg-slate-950 border border-slate-700 text-white text-sm focus:outline-none focus:border-cyan-400"
          >
            <option value="Budget">Budget / Backpacker</option>
            <option value="Balanced">Balanced Comfort</option>
            <option value="Luxury">Luxury / Premium</option>
          </select>
        </div>
        <div>
          <label className="block text-xs font-semibold text-slate-300 uppercase mb-1.5">Preferred Transportation</label>
          <select
            value={form.preferred_transportation}
            onChange={(e) => setForm({ ...form, preferred_transportation: e.target.value })}
            className="w-full px-3.5 py-2.5 rounded-xl bg-slate-950 border border-slate-700 text-white text-sm focus:outline-none focus:border-cyan-400"
          >
            <option value="Any">Any (Best Match)</option>
            <option value="Flight">Flight</option>
            <option value="Train">Train</option>
            <option value="Bus">Bus</option>
            <option value="Road">Road / Car</option>
          </select>
        </div>
      </div>

      <div>
        <label className="block text-xs font-semibold text-slate-300 uppercase mb-2">Interests</label>
        <div className="flex flex-wrap gap-2">
          {INTEREST_OPTIONS.map((item) => {
            const active = form.interests.includes(item);
            return (
              <button
                type="button"
                key={item}
                onClick={() => toggleInterest(item)}
                className={`px-3.5 py-1.5 rounded-full text-xs font-medium transition cursor-pointer ${
                  active
                    ? "bg-cyan-500 text-slate-950 font-semibold"
                    : "bg-slate-800 text-slate-300 hover:bg-slate-700 border border-slate-700"
                }`}
              >
                {item}
              </button>
            );
          })}
        </div>
      </div>

      <div>
        <label className="block text-xs font-semibold text-slate-300 uppercase mb-1.5">Additional Preferences (Optional)</label>
        <input
          type="text"
          value={form.notes}
          onChange={(e) => setForm({ ...form, notes: e.target.value })}
          placeholder="e.g., vegetarian food, wheelchair accessible, relaxed mornings"
          className="w-full px-3.5 py-2.5 rounded-xl bg-slate-950 border border-slate-700 text-white text-sm focus:outline-none focus:border-cyan-400"
        />
      </div>

      <button
        type="submit"
        disabled={loading}
        className="w-full py-3.5 rounded-xl bg-cyan-500 hover:bg-cyan-400 disabled:opacity-60 text-slate-950 font-bold text-base flex items-center justify-center gap-2 transition cursor-pointer"
      >
        <FaPlane />
        {loading ? "Multi-Agent Orchestrator Running..." : "Generate Multi-Agent Travel Plan"}
      </button>
    </form>
  );
}

export default TravelForm;
