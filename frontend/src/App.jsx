import { useState } from "react";
import axios from "axios";

function App() {
  const [productType, setProductType] = useState("");
  const [productDescription, setProductDescription] = useState("");
  const [estimatedBudget, setEstimatedBudget] = useState("");
  const [productStage, setProductStage] = useState("");
  const [guideUrl, setGuideUrl] = useState(null);

  const handleSubmit = async (e) => {
    e.preventDefault();

    try {
      const response = await axios.post(
        "http://localhost:5000/generate-guide",
        {
          productType,
          productDescription,
          estimatedBudget: estimatedBudget || "Not Provided",
          productStage,
        }
      );

      // Set the URL of the generated guide
      setGuideUrl(response.data.guideUrl);
    } catch (error) {
      console.error("Error generating guide:", error);
    }
  };

  return (
    <>
      <div className="title">AI-Based Prototype to Product Transition</div>
      <p className="title-description">
        Transform your innovative ideas into market-ready products effortlessly.{" "}
        <br />
        Our AI-driven system analyzes your prototype, providing a structured{" "}
        <br />
        guide with tailored recommendations, cost analysis, and development{" "}
        <br />
        insights—ensuring a smooth journey from concept to reality.
      </p>
      <div className="container">
        <form className="form" onSubmit={handleSubmit}>
          <table className="form-table">
            <tbody>
              <tr>
                <td className="prompt">
                  <label>Product Type:</label>
                </td>
                <td>
                  <select
                    value={productType}
                    onChange={(e) => setProductType(e.target.value)}
                    required
                  >
                    <option value="">Select...</option>
                    <option value="software">Software</option>
                    <option value="hardware">Hardware</option>
                    <option value="hybrid">Hybrid</option>
                    <option value="others">Others</option>
                  </select>
                </td>
              </tr>
              <tr>
                <td className="prompt">
                  <label>Product Stage:</label>
                </td>
                <td>
                  <select
                    value={productStage}
                    onChange={(e) => setProductStage(e.target.value)}
                    required
                  >
                    <option value="">Select...</option>
                    <option value="idea">Idea</option>
                    <option value="testing">Testing</option>
                    <option value="design">Design</option>
                    <option value="development">Development</option>
                    <option value="prototype">Prototype</option>
                    <option value="market-ready">Market Ready</option>
                    <option value="others">Others</option>
                  </select>
                </td>
              </tr>
              <tr>
                <td className="prompt">
                  <label>Estimated Budget (Optional):</label>
                </td>
                <td>
                  <input
                    className="text"
                    type="number"
                    value={estimatedBudget}
                    onChange={(e) => setEstimatedBudget(e.target.value)}
                    placeholder="Enter budget (optional)"
                  />
                </td>
              </tr>
              <tr>
                <td className="prompt">
                  <label>Product Description:</label>
                </td>
                <td>
                  <textarea
                    className="text"
                    value={productDescription}
                    onChange={(e) => setProductDescription(e.target.value)}
                    required
                    placeholder="Describe your product..."
                  />
                </td>
              </tr>
              <tr>
                <td colSpan="4" className="button-cell">
                  <button className="btn" type="submit">
                    Generate Guide
                  </button>
                </td>
              </tr>
            </tbody>
          </table>
          {/* <div style={{ textAlign: "center", marginTop: "15px" }}>
            <button className="btn" type="submit">
              Generate Guide
            </button>
          </div> */}
        </form>

        {guideUrl && (
          <div style={{textAlign: "center", marginBottom: "25px"}}>
            <h2>Your Guide is Ready!</h2>
            <a
              href={`http://localhost:5000${guideUrl}`}
              target="_blank"
              rel="noopener noreferrer"
            >
              View Guide
            </a>
          </div>
        )}
      </div>
    </>
  );
}

export default App;
