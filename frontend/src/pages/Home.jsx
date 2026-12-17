import Navbar from "../components/Navbar";
import Hero from "../components/Hero";
import FeatureCards from "../components/FeatureCards";
import HowItWorks from "../components/HowItWorks";

function Home() {
  return (
    <div className="min-h-screen bg-slate-950 text-white">
      <Navbar />
      <Hero />
      <FeatureCards />
      <HowItWorks />
    </div>
  );
}

export default Home;
