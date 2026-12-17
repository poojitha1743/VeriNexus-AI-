function HowItWorks() {
  const steps = [
    {
      number: "01",
      title: "Share Preferences",
      description: "Enter origin, destination, dates, travelers, budget, interests, and preferred transport mode.",
    },
    {
      number: "02",
      title: "7 Agents Collaborate Live",
      description:
        "Watch Planner, Research, Weather, Transport, Budget, Itinerary, and Validation agents process real API data.",
    },
    {
      number: "03",
      title: "Save & Revisit Trips",
      description:
        "Review your validated day-by-day itinerary and budget breakdown, and save plans to MongoDB.",
    },
  ];

  return (
    <section className="py-16 px-6 bg-slate-900 border-t border-slate-800">
      <div className="max-w-5xl mx-auto text-center">
        <h2 className="text-3xl font-bold text-white mb-10">How VeriNexus AI Plans Your Trip</h2>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          {steps.map((step) => (
            <div key={step.number} className="p-7 rounded-2xl bg-slate-800/70 border border-slate-700">
              <div className="w-12 h-12 mx-auto mb-4 rounded-full bg-cyan-500 text-slate-950 font-bold text-lg flex items-center justify-center">
                {step.number}
              </div>
              <h3 className="text-xl font-semibold text-white mb-2">{step.title}</h3>
              <p className="text-sm text-slate-300 leading-relaxed">{step.description}</p>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}

export default HowItWorks;
