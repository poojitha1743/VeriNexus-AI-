import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { FaPlaneDeparture } from "react-icons/fa";

function Hero() {
  const navigate = useNavigate();
  const [destination, setDestination] = useState("");

  const handleQuickPlan = (e) => {
    e.preventDefault();
    navigate("/plan", { state: { destination: destination.trim() } });
  };

  return (
    <section className="relative py-20 px-6 bg-gradient-to-br from-slate-950 via-slate-900 to-slate-950 border-b border-slate-800">
      <div className="max-w-4xl mx-auto text-center">
        <div className="inline-flex items-center gap-2 px-4 py-1.5 rounded-full bg-cyan-500/10 border border-cyan-500/30 text-cyan-300 text-xs font-semibold uppercase tracking-wider mb-6">
          7-Agent Collaborative Travel Orchestrator
        </div>
        <h1 className="text-4xl sm:text-6xl font-extrabold text-white tracking-tight mb-5">
          Plan Smarter Trips with <span className="text-cyan-400">VeriNexus AI</span>
        </h1>
        <p className="text-lg text-slate-300 max-w-2xl mx-auto mb-10 leading-relaxed">
          Seven specialized AI agents collaborate in real time—researching attractions, checking live Open-Meteo
          weather, comparing routes, optimizing your budget, and validating every detail of your day-wise itinerary.
        </p>

        <form onSubmit={handleQuickPlan} className="flex flex-col sm:flex-row gap-3 max-w-2xl mx-auto">
          <input
            type="text"
            placeholder="Where do you want to go? (e.g., Kyoto, Jaipur, Paris, Goa)"
            value={destination}
            onChange={(e) => setDestination(e.target.value)}
            className="flex-1 px-6 py-4 rounded-full bg-slate-800/90 border border-slate-700 text-white placeholder-slate-400 focus:outline-none focus:border-cyan-400 text-base"
          />
          <button
            type="submit"
            className="px-8 py-4 rounded-full bg-cyan-500 hover:bg-cyan-400 text-slate-950 font-bold text-base flex items-center justify-center gap-2 transition cursor-pointer"
          >
            <FaPlaneDeparture />
            Launch Planner
          </button>
        </form>
      </div>
    </section>
  );
}

export default Hero;
