import {
  FaBookmark,
  FaCheckCircle,
  FaCloudSun,
  FaExclamationTriangle,
  FaMapMarkerAlt,
  FaRoute,
  FaShieldAlt,
  FaWallet,
} from "react-icons/fa";

function TravelDashboard({ plan, onSavePlan, saving, savedId }) {
  if (!plan) return null;

  const {
    trip_title,
    duration_days,
    destination_summary,
    attractions = [],
    weather,
    transportation,
    budget,
    itinerary = [],
    validation,
    travel_tips = [],
    missing_information = [],
    llm_provider_used,
  } = plan;

  const weatherBadge =
    weather?.data_source === "api_live"
      ? "bg-emerald-500/15 text-emerald-300 border-emerald-500/40"
      : weather?.data_source === "historical_climate_reference"
      ? "bg-amber-500/15 text-amber-300 border-amber-500/40"
      : "bg-red-500/15 text-red-300 border-red-500/40";

  return (
    <div className="space-y-6 mt-6">
      {/* Header Summary Bar */}
      <div className="bg-gradient-to-r from-slate-900 via-slate-900 to-cyan-950/60 border border-slate-800 rounded-2xl p-6 flex flex-col lg:flex-row lg:items-center justify-between gap-4">
        <div>
          <div className="flex flex-wrap items-center gap-2 mb-2">
            <span className="px-2.5 py-0.5 rounded-full text-xs font-semibold bg-cyan-500/20 text-cyan-300 border border-cyan-500/40">
              {duration_days} Days
            </span>
            <span className="px-2.5 py-0.5 rounded-full text-xs font-semibold bg-slate-800 text-slate-300 border border-slate-700">
              Validation Confidence: {validation?.confidence_score ?? 0}%
            </span>
            <span className="px-2.5 py-0.5 rounded-full text-xs bg-slate-800 text-slate-400 border border-slate-700">
              Engine: {llm_provider_used}
            </span>
          </div>
          <h2 className="text-2xl sm:text-3xl font-bold text-white">{trip_title}</h2>
          <p className="text-sm text-slate-300 mt-1.5 max-w-3xl">{destination_summary?.overview}</p>
        </div>

        {onSavePlan && (
          <button
            onClick={onSavePlan}
            disabled={saving || Boolean(savedId)}
            className="px-5 py-3 rounded-xl bg-cyan-500 hover:bg-cyan-400 disabled:opacity-60 text-slate-950 font-bold text-sm flex items-center gap-2 self-start lg:self-center cursor-pointer"
          >
            <FaBookmark />
            {savedId ? "Saved to MongoDB" : saving ? "Saving..." : "Save Travel Plan"}
          </button>
        )}
      </div>

      {missing_information.length > 0 && (
        <div className="p-4 rounded-xl bg-amber-500/10 border border-amber-500/30 text-amber-200 text-sm space-y-1">
          <div className="font-semibold flex items-center gap-2">
            <FaExclamationTriangle /> Planner Notes & Missing Inputs
          </div>
          {missing_information.map((m, idx) => (
            <div key={idx} className="text-xs text-amber-100/90">• {m}</div>
          ))}
        </div>
      )}

      {/* Weather + Budget Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Weather Intelligence */}
        <div className="bg-slate-900/90 border border-slate-800 rounded-2xl p-5 space-y-4">
          <div className="flex items-center justify-between">
            <h3 className="text-lg font-bold text-white flex items-center gap-2">
              <FaCloudSun className="text-amber-400" /> Weather Intelligence
            </h3>
            <span className={`text-xs px-2.5 py-0.5 rounded-full border font-medium ${weatherBadge}`}>
              {weather?.data_source}
            </span>
          </div>
          <p className="text-xs text-slate-300">{weather?.summary}</p>

          {weather?.daily_forecast?.length > 0 && (
            <div className="grid grid-cols-2 sm:grid-cols-3 gap-2.5">
              {weather.daily_forecast.slice(0, 6).map((d) => (
                <div key={d.date} className="p-3 rounded-xl bg-slate-950 border border-slate-800">
                  <div className="text-xs font-semibold text-cyan-300">{d.date}</div>
                  <div className="text-xs text-white mt-0.5">{d.condition}</div>
                  <div className="text-xs text-slate-400 mt-1">
                    {d.temp_min_c ?? "--"}°C – {d.temp_max_c ?? "--"}°C
                  </div>
                  {d.precipitation_mm !== null && (
                    <div className="text-[11px] text-slate-500">Rain: {d.precipitation_mm} mm</div>
                  )}
                </div>
              ))}
            </div>
          )}

          <div className="space-y-1">
            {weather?.recommended_activity_adjustments?.map((adj, i) => (
              <div key={i} className="text-xs text-slate-300">• {adj}</div>
            ))}
          </div>
        </div>

        {/* Budget Breakdown */}
        <div className="bg-slate-900/90 border border-slate-800 rounded-2xl p-5 space-y-4">
          <div className="flex items-center justify-between">
            <h3 className="text-lg font-bold text-white flex items-center gap-2">
              <FaWallet className="text-violet-400" /> Budget Optimization
            </h3>
            <span
              className={`text-xs px-2.5 py-0.5 rounded-full border font-semibold ${
                budget?.exceeds_budget
                  ? "bg-red-500/15 text-red-300 border-red-500/40"
                  : "bg-emerald-500/15 text-emerald-300 border-emerald-500/40"
              }`}
            >
              {budget?.exceeds_budget ? "Over Budget" : "Within Budget"}
            </span>
          </div>

          <div className="grid grid-cols-3 gap-3 text-center">
            <div className="p-3 rounded-xl bg-slate-950 border border-slate-800">
              <div className="text-[11px] text-slate-400 uppercase">Target</div>
              <div className="text-base font-bold text-white">
                {budget?.currency} {budget?.total_budget?.toLocaleString()}
              </div>
            </div>
            <div className="p-3 rounded-xl bg-slate-950 border border-slate-800">
              <div className="text-[11px] text-slate-400 uppercase">Estimated</div>
              <div className="text-base font-bold text-cyan-300">
                {budget?.currency} {budget?.estimated_total_cost?.toLocaleString()}
              </div>
            </div>
            <div className="p-3 rounded-xl bg-slate-950 border border-slate-800">
              <div className="text-[11px] text-slate-400 uppercase">Per Person</div>
              <div className="text-base font-bold text-slate-200">
                {budget?.currency} {budget?.cost_per_person?.toLocaleString()}
              </div>
            </div>
          </div>

          <div className="space-y-2">
            {budget?.categories?.map((cat) => (
              <div key={cat.category} className="space-y-1">
                <div className="flex justify-between text-xs">
                  <span className="text-slate-200 font-medium">{cat.category}</span>
                  <span className="text-slate-300">
                    {budget.currency} {cat.estimated_amount.toLocaleString()} ({cat.share_pct}%)
                  </span>
                </div>
                <div className="h-1.5 w-full bg-slate-800 rounded-full overflow-hidden">
                  <div className="h-full bg-cyan-500 rounded-full" style={{ width: `${Math.min(cat.share_pct, 100)}%` }} />
                </div>
              </div>
            ))}
          </div>

          <div className="pt-1 space-y-1">
            {budget?.cost_saving_alternatives?.map((tip, i) => (
              <div key={i} className="text-xs text-slate-300">• {tip}</div>
            ))}
          </div>
        </div>
      </div>

      {/* Transportation Comparison */}
      <div className="bg-slate-900/90 border border-slate-800 rounded-2xl p-5 space-y-3">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
          <h3 className="text-lg font-bold text-white flex items-center gap-2">
            <FaRoute className="text-emerald-400" /> Transportation Options
          </h3>
          <span className="text-xs text-slate-400">{transportation?.disclaimer}</span>
        </div>
        <p className="text-xs text-slate-300">{transportation?.summary}</p>
        {transportation?.options?.length > 0 && (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-3 pt-1">
            {transportation.options.map((opt) => (
              <div
                key={opt.mode}
                className={`p-4 rounded-xl border ${
                  opt.is_recommended
                    ? "bg-cyan-500/10 border-cyan-500/40"
                    : "bg-slate-950 border-slate-800"
                }`}
              >
                <div className="flex items-center justify-between mb-1">
                  <span className="font-bold text-white text-sm">{opt.mode}</span>
                  <span className="text-[10px] px-2 py-0.5 rounded bg-slate-800 text-slate-300 border border-slate-700">
                    {opt.data_source}
                  </span>
                </div>
                <div className="text-xs text-slate-400 mb-2">{opt.provider_or_route}</div>
                <div className="text-sm font-bold text-cyan-300">
                  {opt.currency} {opt.estimated_cost_total.toLocaleString()} total
                </div>
                <div className="text-xs text-slate-300 mt-0.5">{opt.estimated_duration}</div>
                <div className="text-[11px] text-slate-400 mt-2">{opt.notes}</div>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Recommended Attractions */}
      <div className="bg-slate-900/90 border border-slate-800 rounded-2xl p-5 space-y-3">
        <h3 className="text-lg font-bold text-white flex items-center gap-2">
          <FaMapMarkerAlt className="text-cyan-400" /> Recommended Attractions ({attractions.length})
        </h3>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3">
          {attractions.map((att, idx) => (
            <div key={idx} className="p-4 rounded-xl bg-slate-950 border border-slate-800 flex flex-col justify-between">
              <div>
                <div className="flex items-center justify-between gap-2 mb-1">
                  <span className="font-semibold text-white text-sm">{att.name}</span>
                  <span className="text-[10px] px-2 py-0.5 rounded bg-slate-800 text-cyan-300">{att.category}</span>
                </div>
                <p className="text-xs text-slate-400 leading-relaxed">{att.description}</p>
                <p className="text-[11px] text-cyan-200/80 mt-2">Why: {att.why_recommended}</p>
              </div>
              <div className="flex items-center justify-between mt-3 pt-2 border-t border-slate-800 text-[11px] text-slate-400">
                <span>~{att.estimated_duration_hours} hrs</span>
                {att.url ? (
                  <a href={att.url} target="_blank" rel="noreferrer" className="text-cyan-400 hover:underline">
                    Source ({att.source})
                  </a>
                ) : (
                  <span>{att.source}</span>
                )}
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Day-Wise Itinerary */}
      <div className="space-y-4">
        <h3 className="text-xl font-bold text-white">Day-Wise Travel Itinerary</h3>
        {itinerary.map((day) => (
          <div key={day.day_number} className="bg-slate-900/90 border border-slate-800 rounded-2xl p-5 space-y-4">
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 border-b border-slate-800 pb-3">
              <div>
                <span className="text-xs font-bold uppercase text-cyan-400">
                  Day {day.day_number} • {day.date}
                </span>
                <h4 className="text-lg font-bold text-white">{day.theme}</h4>
              </div>
              <div className="text-right">
                <div className="text-xs text-slate-400">Est. Daily Expense</div>
                <div className="text-sm font-bold text-emerald-300">
                  {budget?.currency} {day.estimated_daily_expense?.toLocaleString()}
                </div>
              </div>
            </div>

            <div className="text-xs text-amber-200/90 bg-slate-950 px-3 py-2 rounded-lg border border-slate-800">
              <strong>Weather:</strong> {day.weather_note} &nbsp;|&nbsp; <strong>Transit:</strong> {day.transportation_suggestion}
            </div>

            <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
              {day.activities?.map((act, idx) => (
                <div key={idx} className="p-4 rounded-xl bg-slate-950 border border-slate-800 space-y-1.5">
                  <div className="text-[11px] font-semibold text-cyan-400">{act.time_slot}</div>
                  <div className="text-sm font-bold text-white">{act.place}</div>
                  <p className="text-xs text-slate-300 leading-relaxed">{act.description}</p>
                  <div className="pt-2 text-[11px] text-slate-400 flex justify-between border-t border-slate-800">
                    <span>{act.duration}</span>
                    <span>
                      {budget?.currency} {act.estimated_cost}
                    </span>
                  </div>
                  <div className="text-[11px] text-slate-500">{act.transport_note}</div>
                </div>
              ))}
            </div>
          </div>
        ))}
      </div>

      {/* Validation & Travel Tips */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="bg-slate-900/90 border border-slate-800 rounded-2xl p-5 space-y-3">
          <h3 className="text-lg font-bold text-white flex items-center gap-2">
            <FaShieldAlt className="text-cyan-400" /> Travel Validation Report
          </h3>
          <div className="space-y-2">
            {validation?.checks?.map((chk) => (
              <div key={chk.check_name} className="flex items-start gap-2.5 text-xs p-2.5 rounded-lg bg-slate-950 border border-slate-800">
                <FaCheckCircle className={`mt-0.5 ${chk.passed ? "text-emerald-400" : "text-amber-400"}`} />
                <div>
                  <div className="font-semibold text-white">{chk.check_name}</div>
                  <div className="text-slate-400">{chk.details}</div>
                </div>
              </div>
            ))}
          </div>
          {validation?.factual_grounding_notes?.map((n, i) => (
            <div key={i} className="text-[11px] text-slate-400">• {n}</div>
          ))}
        </div>

        <div className="bg-slate-900/90 border border-slate-800 rounded-2xl p-5 space-y-3">
          <h3 className="text-lg font-bold text-white">Essential Travel Tips</h3>
          <ul className="space-y-2">
            {travel_tips.map((tip, i) => (
              <li key={i} className="text-xs text-slate-300 p-2.5 rounded-lg bg-slate-950 border border-slate-800">
                {tip}
              </li>
            ))}
          </ul>
        </div>
      </div>
    </div>
  );
}

export default TravelDashboard;
