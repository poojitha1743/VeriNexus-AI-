import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import Navbar from "../components/Navbar";
import AgentActivityPanel from "../components/AgentActivityPanel";
import TravelDashboard from "../components/TravelDashboard";
import API from "../services/api";

function Result() {
  const { id } = useParams();
  const [plan, setPlan] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    API.get(`/api/travel/plans/${id}`)
      .then((res) => setPlan(res.data))
      .catch((err) => setError(err.response?.data?.detail || "Could not load saved itinerary."))
      .finally(() => setLoading(false));
  }, [id]);

  return (
    <div className="min-h-screen bg-slate-950 text-white">
      <Navbar />
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-6">
        <div className="flex items-center justify-between">
          <Link to="/history" className="text-sm text-cyan-400 hover:underline">
            ← Back to Saved Trips
          </Link>
        </div>

        {loading && <div className="text-slate-400 text-sm">Loading saved travel plan...</div>}
        {error && (
          <div className="p-4 rounded-xl bg-red-500/15 border border-red-500/40 text-red-200 text-sm">{error}</div>
        )}
        {plan && (
          <>
            <TravelDashboard plan={plan} savedId={plan.plan_id} />
            <AgentActivityPanel agents={plan.agent_activity || []} />
          </>
        )}
      </main>
    </div>
  );
}

export default Result;
