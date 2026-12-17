import { useState } from "react";
import { useLocation, useNavigate } from "react-router-dom";
import Navbar from "../components/Navbar";
import TravelForm from "../components/TravelForm";
import AgentActivityPanel from "../components/AgentActivityPanel";
import TravelDashboard from "../components/TravelDashboard";
import API, { streamTravelPlan } from "../services/api";
import { useAuth } from "../context/AuthContext";

function PlanTrip() {
  const location = useLocation();
  const navigate = useNavigate();
  const { isAuthenticated } = useAuth();

  const [loading, setLoading] = useState(false);
  const [agents, setAgents] = useState([]);
  const [plan, setPlan] = useState(null);
  const [error, setError] = useState("");
  const [saving, setSaving] = useState(false);
  const [savedId, setSavedId] = useState(null);

  const handlePlanSubmit = async (preferences) => {
    setLoading(true);
    setError("");
    setPlan(null);
    setSavedId(null);

    try {
      const finalPlan = await streamTravelPlan(preferences, (evt) => {
        if (evt.agents) {
          setAgents(evt.agents);
        }
      });
      if (finalPlan) {
        setPlan(finalPlan);
      }
    } catch (err) {
      setError(err.message || "Failed to generate travel plan.");
    } finally {
      setLoading(false);
    }
  };

  const handleSavePlan = async () => {
    if (!plan) return;
    if (!isAuthenticated) {
      navigate("/auth", { state: { message: "Sign in to save travel plans to your MongoDB account." } });
      return;
    }
    setSaving(true);
    setError("");
    try {
      const res = await API.post("/api/travel/plans", { plan });
      setSavedId(res.data.plan_id);
    } catch (err) {
      setError(err.response?.data?.detail || "Could not save travel plan.");
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="min-h-screen bg-slate-950 text-white">
      <Navbar />
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="mb-6">
          <h1 className="text-3xl font-bold text-white">AI Travel Planning Dashboard</h1>
          <p className="text-sm text-slate-400">
            Collaborate with 7 specialized AI agents to research, forecast, budget, and validate your itinerary.
          </p>
        </div>

        {error && (
          <div className="mb-6 p-4 rounded-xl bg-red-500/15 border border-red-500/40 text-red-200 text-sm">
            {error}
          </div>
        )}

        <div className="grid grid-cols-1 xl:grid-cols-12 gap-6 items-start">
          <div className="xl:col-span-7">
            <TravelForm
              initialDestination={location.state?.destination || ""}
              onSubmit={handlePlanSubmit}
              loading={loading}
            />
          </div>
          <div className="xl:col-span-5">
            {agents.length > 0 ? (
              <AgentActivityPanel agents={agents} />
            ) : (
              <div className="bg-slate-900/70 border border-slate-800 rounded-2xl p-6 text-slate-400 text-sm space-y-2">
                <div className="text-white font-semibold text-base">Multi-Agent Activity Monitor</div>
                <p>
                  Submit your trip preferences to observe real-time progress across Travel Planner, Destination
                  Research, Weather Intelligence, Transportation, Budget Optimization, Itinerary Generation, and
                  Validation agents.
                </p>
              </div>
            )}
          </div>
        </div>

        <TravelDashboard plan={plan} onSavePlan={handleSavePlan} saving={saving} savedId={savedId} />
      </main>
    </div>
  );
}

export default PlanTrip;
