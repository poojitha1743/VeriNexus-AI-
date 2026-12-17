import { Navigate, Route, Routes } from "react-router-dom";
import { AuthProvider } from "./context/AuthContext";
import Auth from "./pages/Auth";
import FactChecker from "./pages/FactChecker";
import History from "./pages/History";
import Home from "./pages/Home";
import PlanTrip from "./pages/PlanTrip";
import Result from "./pages/Result";

function App() {
  return (
    <AuthProvider>
      <Routes>
        <Route path="/" element={<Home />} />
        <Route path="/plan" element={<PlanTrip />} />
        <Route path="/history" element={<History />} />
        <Route path="/trips/:id" element={<Result />} />
        <Route path="/verify" element={<FactChecker />} />
        <Route path="/auth" element={<Auth />} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </AuthProvider>
  );
}

export default App;
