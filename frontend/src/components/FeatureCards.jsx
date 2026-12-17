import { FaCheckDouble, FaCloudSun, FaMapMarkedAlt, FaRoute, FaWallet } from "react-icons/fa";

function FeatureCards() {
  const cards = [
    {
      icon: <FaMapMarkedAlt className="text-3xl text-cyan-400" />,
      title: "Destination & Attractions",
      desc: "Discovers real landmarks and local experiences tailored to your interests via Wikipedia GeoSearch and web search.",
    },
    {
      icon: <FaCloudSun className="text-3xl text-amber-400" />,
      title: "Weather Intelligence",
      desc: "Fetches live Open-Meteo forecasts or seasonal climate references and adapts daily plans for rain or heat.",
    },
    {
      icon: <FaRoute className="text-3xl text-emerald-400" />,
      title: "Transport & Routing",
      desc: "Computes real road distances via OSRM and compares flights, trains, buses, and driving transparently.",
    },
    {
      icon: <FaWallet className="text-3xl text-violet-400" />,
      title: "Budget Optimization",
      desc: "Breaks down lodging, transit, dining, and activities with overrun alerts and actionable cost-saving alternatives.",
    },
    {
      icon: <FaCheckDouble className="text-3xl text-sky-400" />,
      title: "Travel Validation Agent",
      desc: "Audits itinerary duration, budget math, and external API grounding before returning your final plan.",
    },
  ];

  return (
    <section className="py-16 px-6 bg-slate-950">
      <div className="max-w-7xl mx-auto">
        <h2 className="text-3xl font-bold text-white text-center mb-10">Specialized Multi-Agent Intelligence</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-5">
          {cards.map((c) => (
            <div
              key={c.title}
              className="p-6 rounded-2xl bg-slate-900/80 border border-slate-800 hover:border-cyan-500/40 transition"
            >
              <div className="mb-4">{c.icon}</div>
              <h3 className="text-lg font-semibold text-white mb-2">{c.title}</h3>
              <p className="text-sm text-slate-400 leading-relaxed">{c.desc}</p>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}

export default FeatureCards;
