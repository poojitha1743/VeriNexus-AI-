import { useLocation } from "react-router-dom";
import { useState } from "react";
import "../App.css";

function Verify() {
  const location = useLocation();

  const [claim, setClaim] = useState(location.state?.claim || "");

  return (
    <div className="verifyPage">
      <h1>AI Fact Verification</h1>

      <p>
        Paste any claim, news article, or statement below. VeriNexus AI will
        verify it using multiple AI agents and trusted sources.
      </p>

      <textarea
        value={claim}
        onChange={(e) => setClaim(e.target.value)}
        placeholder="Enter a claim..."
      />

      <button className="verifyBigBtn">
        Verify Claim
      </button>
    </div>
  );
}

export default Verify;