import { useState } from "react";
import { FaCheckCircle, FaGlobe, FaSearch } from "react-icons/fa";
import Navbar from "../components/Navbar";
import API from "../services/api";

function FactChecker() {
  const [claim, setClaim] = useState("");
  const [analysis, setAnalysis] = useState("");
  const [sources, setSources] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const verifyClaim = async () => {
    if (!claim.trim()) {
      setError("Please enter a travel or general claim to verify.");
      return;
    }
    setError("");
    setLoading(true);
    try {
      const response = await API.post("/verify", { claim });
      const rawAnalysis = response.data.analysis;
      setAnalysis(typeof rawAnalysis === "string" ? rawAnalysis : JSON.stringify(rawAnalysis, null, 2));
      setSources(response.data.sources || []);
    } catch (err) {
      setError(err.response?.data?.detail || "Fact verification service error.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-slate-950 text-white">
      <Navbar />
      <div className="max-w-4xl mx-auto px-4 py-10">
        <div className="bg-slate-900 border border-slate-800 rounded-2xl shadow-2xl p-8">
          <h1 className="text-3xl font-bold text-center text-cyan-400 mb-2">VeriNexus Claim Verifier</h1>
          <p className="text-center text-slate-400 text-sm mb-6">
            Preserved AI Fact Verification module — verify travel advisories, visa notes, or general claims against web sources
          </p>

          {error && (
            <div className="mb-4 p-3 rounded-xl bg-red-500/15 border border-red-500/40 text-red-200 text-sm">{error}</div>
          )}

          <textarea
            rows="4"
            placeholder="Enter any claim here..."
            className="w-full rounded-xl bg-slate-950 border border-slate-700 p-4 text-white text-sm"
            value={claim}
            onChange={(e) => setClaim(e.target.value)}
          />

          <button
            onClick={verifyClaim}
            disabled={loading}
            className="mt-4 w-full bg-cyan-500 hover:bg-cyan-400 text-slate-950 font-bold py-3.5 rounded-xl flex justify-center items-center gap-2 cursor-pointer"
          >
            <FaSearch />
            {loading ? "Verifying..." : "Verify Claim"}
          </button>

          {analysis && (
            <div className="mt-8 bg-slate-950 border border-slate-800 rounded-xl p-6 space-y-4">
              <h2 className="text-xl font-bold text-emerald-400 flex items-center gap-2">
                <FaCheckCircle /> Analysis
              </h2>
              <p className="text-slate-200 text-sm leading-6 whitespace-pre-wrap">{analysis}</p>

              <h3 className="text-lg font-bold text-cyan-400 flex items-center gap-2 pt-4">
                <FaGlobe /> Sources
              </h3>
              {sources.length === 0 ? (
                <p className="text-slate-400 text-sm">No Sources Found</p>
              ) : (
                sources.map((source, index) => (
                  <div key={index} className="bg-slate-900 rounded-lg p-4 border border-slate-800">
                    <h4 className="text-cyan-400 font-semibold text-sm">{source.title}</h4>
                    <p className="text-slate-300 text-xs mt-1">{source.body}</p>
                    {(source.url || source.href) && (
                      <a
                        href={source.url || source.href}
                        target="_blank"
                        rel="noreferrer"
                        className="text-blue-400 underline text-xs break-all block mt-2"
                      >
                        {source.url || source.href}
                      </a>
                    )}
                  </div>
                ))
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

export default FactChecker;
