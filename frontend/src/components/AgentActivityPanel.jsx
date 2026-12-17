import { FaCheckCircle, FaClock, FaForward, FaSpinner, FaTimesCircle } from "react-icons/fa";

const STATUS_STYLES = {
  completed: {
    badge: "bg-emerald-500/15 text-emerald-300 border-emerald-500/40",
    icon: <FaCheckCircle className="text-emerald-400" />,
    label: "Completed",
  },
  running: {
    badge: "bg-cyan-500/20 text-cyan-300 border-cyan-400/50",
    icon: <FaSpinner className="text-cyan-400 animate-spin" />,
    label: "Working",
  },
  skipped: {
    badge: "bg-amber-500/15 text-amber-300 border-amber-500/40",
    icon: <FaForward className="text-amber-400" />,
    label: "Skipped",
  },
  failed: {
    badge: "bg-red-500/15 text-red-300 border-red-500/40",
    icon: <FaTimesCircle className="text-red-400" />,
    label: "Failed",
  },
  pending: {
    badge: "bg-slate-800 text-slate-400 border-slate-700",
    icon: <FaClock className="text-slate-500" />,
    label: "Queued",
  },
};

function AgentActivityPanel({ agents = [] }) {
  if (!agents.length) return null;

  const completedCount = agents.filter((a) => a.status === "completed" || a.status === "skipped").length;

  return (
    <div className="bg-slate-900/90 border border-slate-800 rounded-2xl p-5 shadow-xl">
      <div className="flex items-center justify-between mb-4">
        <div>
          <h3 className="text-base font-bold text-white">Multi-Agent Activity Pipeline</h3>
          <p className="text-xs text-slate-400">Live execution status reported directly by backend orchestrator</p>
        </div>
        <span className="text-xs font-semibold px-3 py-1 rounded-full bg-slate-800 text-cyan-300 border border-slate-700">
          {completedCount} / {agents.length} Finished
        </span>
      </div>

      <div className="space-y-2.5">
        {agents.map((agent) => {
          const st = STATUS_STYLES[agent.status] || STATUS_STYLES.pending;
          return (
            <div
              key={agent.agent_id}
              className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 p-3 rounded-xl bg-slate-950/80 border border-slate-800"
            >
              <div className="flex items-start gap-3">
                <div className="mt-0.5 text-base">{st.icon}</div>
                <div>
                  <div className="text-sm font-semibold text-white">{agent.agent_name}</div>
                  <div className="text-xs text-slate-400">{agent.summary}</div>
                </div>
              </div>
              <div className="flex items-center gap-2 self-end sm:self-center">
                {agent.data_source && (
                  <span className="text-[11px] px-2 py-0.5 rounded bg-slate-800 text-slate-300 border border-slate-700">
                    {agent.data_source}
                  </span>
                )}
                {agent.duration_ms !== null && agent.duration_ms !== undefined && (
                  <span className="text-[11px] text-slate-400 font-mono">{agent.duration_ms}ms</span>
                )}
                <span className={`text-[11px] font-semibold px-2.5 py-0.5 rounded-full border ${st.badge}`}>
                  {st.label}
                </span>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}

export default AgentActivityPanel;
