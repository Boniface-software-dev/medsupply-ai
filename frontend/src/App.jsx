
import { useEffect, useState } from "react";
import "./App.css";

const API = "http://127.0.0.1:8000";

function App() {
  const [health, setHealth] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    async function checkBackend() {
      try {
        const response = await fetch(`${API}/api/health`);
        if (!response.ok) throw new Error(`API returned ${response.status}`);
        const data = await response.json();
        setHealth(data);
        setError("");
      } catch (err) {
        setError(err.message || "Could not connect to the API");
      } finally {
        setLoading(false);
      }
    }

    checkBackend();
  }, []);

  return (
    <div className="app">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-icon">M</div>
          <div>
            <h2>MedSupply AI</h2>
            <span>Healthcare operations</span>
          </div>
        </div>

        <p className="nav-label">WORKSPACE</p>
        <a className="nav-item active" href="#overview">▦ Overview</a>
        <a className="nav-item" href="#inventory">▤ Inventory</a>
        <a className="nav-item" href="#procurement">⇄ Procurement</a>
        <a className="nav-item" href="#audit">◷ Audit trail</a>

        <div className="sidebar-bottom">
          <span className="online-dot" />
          API connection monitor
        </div>
      </aside>

      <main className="main">
        <header className="topbar">
          <div>
            <p className="eyebrow">OPERATIONS / OVERVIEW</p>
            <h1>Dashboard</h1>
          </div>
          <a className="docs-button" href={`${API}/docs`} target="_blank" rel="noreferrer">
            API documentation ↗
          </a>
        </header>

        <section className="welcome">
          <div>
            <p className="eyebrow light">MEDICAL SUPPLY MANAGEMENT</p>
            <h2>Welcome to MedSupply AI</h2>
            <p>
              A secure foundation for healthcare inventory, stock movements,
              and operational visibility.
            </p>
          </div>
          <div className="welcome-symbol">✚</div>
        </section>

        <section className="section-heading" id="overview">
          <div>
            <h2>System overview</h2>
            <p>Current application capabilities and service status.</p>
          </div>
        </section>

        <section className="cards">
          <article className="metric-card">
            <span className="metric-icon">⌁</span>
            <p className="metric-label">Backend API</p>
            <h3>{loading ? "Checking..." : error ? "Offline" : "Connected"}</h3>
            <span className={error ? "status bad" : "status good"}>
              {loading ? "Checking connection" : error ? error : "Health endpoint responding"}
            </span>
          </article>

          <article className="metric-card" id="inventory">
            <span className="metric-icon">▤</span>
            <p className="metric-label">Inventory management</p>
            <h3>Available</h3>
            <span className="status good">Stock movement workflows implemented</span>
          </article>

          <article className="metric-card">
            <span className="metric-icon">♙</span>
            <p className="metric-label">Access control</p>
            <h3>Role-based</h3>
            <span className="status good">Authentication and permissions implemented</span>
          </article>

          <article className="metric-card" id="audit">
            <span className="metric-icon">◷</span>
            <p className="metric-label">Audit trail</p>
            <h3>Enabled</h3>
            <span className="status good">Inventory activity logging implemented</span>
          </article>
        </section>

        <section className="content-grid">
          <article className="panel">
            <div className="panel-heading">
              <div>
                <h2>Service health</h2>
                <p>Live response from the backend.</p>
              </div>
              <span className={error ? "pill offline" : "pill"}>
                {loading ? "Checking" : error ? "Offline" : "Operational"}
              </span>
            </div>

            {error ? (
              <p className="error-message">{error}</p>
            ) : (
              <pre>{loading ? "Connecting to API..." : JSON.stringify(health, null, 2)}</pre>
            )}
          </article>

          <article className="panel" id="procurement">
            <div className="panel-heading">
              <div>
                <h2>Development roadmap</h2>
                <p>Planned capabilities</p>
              </div>
            </div>
            <div className="roadmap-item">
              <span className="roadmap-dot complete" />
              <div><strong>Inventory foundation</strong><p>Products, stock receipts and issues</p></div>
            </div>
            <div className="roadmap-item">
              <span className="roadmap-dot complete" />
              <div><strong>Security and audit</strong><p>Authentication, permissions and activity logs</p></div>
            </div>
            <div className="roadmap-item">
              <span className="roadmap-dot pending" />
              <div><strong>Procurement workflows</strong><p>Supplier and purchase order management</p></div>
            </div>
            <div className="roadmap-item">
              <span className="roadmap-dot pending" />
              <div><strong>AI-assisted operations</strong><p>Demand insights and document analysis</p></div>
            </div>
          </article>
        </section>

        <footer>MedSupply AI · Development prototype · {new Date().getFullYear()}</footer>
      </main>
    </div>
  );
}

export default App;
