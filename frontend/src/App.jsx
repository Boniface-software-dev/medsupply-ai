
import { useEffect, useState } from "react";
import "./App.css";

const API =
  import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000";
const TOKEN_KEY = "medsupply_access_token";

const EMPTY_PRODUCT = {
  sku: "",
  name: "",
  category: "",
  unit: "Box",
  unit_cost_cents: "0",
  reorder_level: "0",
  expiry_tracked: false,
};

function App() {
  const [token, setToken] = useState(
    () => sessionStorage.getItem(TOKEN_KEY) || ""
  );
  const [user, setUser] = useState(null);
  const canWriteInventory = [
  "admin",
  "warehouse_manager",
  "demo",
].includes(user?.role);

  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [loading, setLoading] = useState(false);
  const [checkingSession, setCheckingSession] = useState(true);
  const [error, setError] = useState("");

  const [health, setHealth] = useState(null);
  const [products, setProducts] = useState([]);
  const [warehouses, setWarehouses] = useState([]);
  const [balances, setBalances] = useState([]);
  const [lowStock, setLowStock] = useState([]);
  // AI ASSISTANT STATE
const [aiQuestion, setAiQuestion] = useState("");
const [aiAnswer, setAiAnswer] = useState("");
const [aiLoading, setAiLoading] = useState(false);
const [aiError, setAiError] = useState("");

  const [productForm, setProductForm] = useState(EMPTY_PRODUCT);
  const [productLoading, setProductLoading] = useState(false);
  const [productMessage, setProductMessage] = useState({
    type: "",
    text: "",
  });

 const EMPTY_WAREHOUSE = {
  code: "",
  name: "",
  location: "",
};

const [warehouseForm, setWarehouseForm] = useState(EMPTY_WAREHOUSE);
const [warehouseMessage, setWarehouseMessage] = useState("");
const [warehouseLoading, setWarehouseLoading] = useState(false); 

//STOCK MOVEMENT STATE
const EMPTY_MOVEMENT = {
  product_id: "",
  warehouse_id: "",
  movement_type: "receipt",
  quantity: "1",
  reference: "",
  expiry_date: "",
};

const [movementForm, setMovementForm] = useState(EMPTY_MOVEMENT);
const [movementLoading, setMovementLoading] = useState(false);
const [movementMessage, setMovementMessage] = useState({
  type: "",
  text: "",
});

  async function loadDashboard(accessToken) {
    const headers = {
      Authorization: `Bearer ${accessToken}`,
      Accept: "application/json",
    };

    const endpoints = [
      { url: "/api/auth/me", setter: setUser },
      { url: "/api/products", setter: setProducts },
      { url: "/api/warehouses", setter: setWarehouses },
      { url: "/api/inventory/balances", setter: setBalances },
      { url: "/api/inventory/low-stock", setter: setLowStock },
    ];

    await Promise.all(
      endpoints.map(async ({ url, setter }) => {
        const response = await fetch(`${API}${url}`, { headers });

        if (response.status === 401) {
          throw new Error("Your session has expired. Please sign in again.");
        }

        if (!response.ok) {
          throw new Error(
            `Could not load ${url}. Server returned ${response.status}.`
          );
        }

        const data = await response.json();
        setter(data);
      })
    );
  }

  async function checkHealth() {
    try {
      const response = await fetch(`${API}/api/health`);

      if (!response.ok) {
        throw new Error("Backend unavailable");
      }

      setHealth(await response.json());
    } catch {
      setHealth(null);
    }
  }

  function signOut() {
    sessionStorage.removeItem(TOKEN_KEY);
    setToken("");
    setUser(null);
    setProducts([]);
    setWarehouses([]);
    setBalances([]);
    setLowStock([]);
    setPassword("");
    setError("");
    setProductMessage({ type: "", text: "" });
  }

  useEffect(() => {
    let active = true;

    async function restoreSession() {
      if (!token) {
        setCheckingSession(false);
        return;
      }

      try {
        await loadDashboard(token);
      } catch (err) {
        if (active) {
          sessionStorage.removeItem(TOKEN_KEY);
          setToken("");
          setUser(null);
          setError(err.message);
        }
      } finally {
        if (active) {
          setCheckingSession(false);
        }
      }
    }

    restoreSession();

    return () => {
      active = false;
    };
  }, []);

  useEffect(() => {
    checkHealth();
  }, []);

  async function handleLogin(event) {
    event.preventDefault();
    setError("");
    setLoading(true);

    try {
      const body = new URLSearchParams();
      body.append("username", email);
      body.append("password", password);

      const response = await fetch(`${API}/api/auth/login`, {
        method: "POST",
        headers: {
          "Content-Type": "application/x-www-form-urlencoded",
          Accept: "application/json",
        },
        body,
      });

      if (!response.ok) {
        if (response.status === 401) {
          throw new Error("Incorrect email or password.");
        }

        throw new Error(`Login failed: HTTP ${response.status}`);
      }

      const data = await response.json();

      if (!data.access_token) {
        throw new Error("The server did not return an access token.");
      }

      sessionStorage.setItem(TOKEN_KEY, data.access_token);
      setToken(data.access_token);
      setPassword("");

      await loadDashboard(data.access_token);
    } catch (err) {
      sessionStorage.removeItem(TOKEN_KEY);
      setToken("");
      setUser(null);
      setError(err.message || "Unable to connect to the backend.");
    } finally {
      setLoading(false);
    }
  }

  function updateProductField(event) {
    const { name, value, type, checked } = event.target;

    setProductForm((previous) => ({
      ...previous,
      [name]: type === "checkbox" ? checked : value,
    }));
  }

  async function handleCreateProduct(event) {
    event.preventDefault();

    setProductLoading(true);
    setProductMessage({ type: "", text: "" });

    try {
      const payload = {
        ...productForm,
        sku: productForm.sku.trim(),
        name: productForm.name.trim(),
        category: productForm.category.trim(),
        unit: productForm.unit.trim(),
        unit_cost_cents: Number(productForm.unit_cost_cents),
        reorder_level: Number(productForm.reorder_level),
      };

      const response = await fetch(`${API}/api/products`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${token}`,
          Accept: "application/json",
        },
        body: JSON.stringify(payload),
      });

      const data = await response.json();

      if (response.status === 401) {
        throw new Error("Your session has expired. Please sign in again.");
      }

      if (!response.ok) {
        const detail = Array.isArray(data.detail)
          ? data.detail.map((item) => item.msg).join(", ")
          : data.detail;

        throw new Error(detail || "Product registration failed.");
      }

      setProducts((previous) => [...previous, data]);
      setProductForm(EMPTY_PRODUCT);

      setProductMessage({
        type: "success",
        text: `${data.name} was successfully registered.`,
      });
    } catch (err) {
      setProductMessage({
        type: "error",
        text: err.message || "Unable to register product.",
      });
    } finally {
      setProductLoading(false);
    }
  }


async function handleCreateWarehouse(event) {
  event.preventDefault();
  setWarehouseLoading(true);
  setWarehouseMessage("");

  try {
    const response = await fetch(`${API}/api/warehouses`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${token}`,
        Accept: "application/json",
      },
      body: JSON.stringify({
        code: warehouseForm.code.trim(),
        name: warehouseForm.name.trim(),
        location: warehouseForm.location.trim() || null,
      }),
    });

    const data = await response.json();

    if (!response.ok) {
      const detail = Array.isArray(data.detail)
        ? data.detail.map((item) => item.msg).join(", ")
        : data.detail;

      throw new Error(detail || "Could not register warehouse.");
    }

    setWarehouses((previous) => [...previous, data]);
    setWarehouseForm(EMPTY_WAREHOUSE);
    setWarehouseMessage("Warehouse registered successfully!");
  } catch (err) {
    setWarehouseMessage(err.message || "Unable to register warehouse.");
  } finally {
    setWarehouseLoading(false);
  }
}
async function handleCreateMovement(event) {
  event.preventDefault();

  setMovementLoading(true);
  setMovementMessage({ type: "", text: "" });

  try {
    const quantity = Number(movementForm.quantity);

    if (!Number.isInteger(quantity) || quantity === 0) {
      throw new Error("Quantity must be a non-zero whole number.");
    }

    if (
      movementForm.movement_type !== "adjustment" &&
      quantity < 0
    ) {
      throw new Error("Receipt and issue quantities must be positive.");
    }

    const selectedProduct = products.find(
      (product) => product.id === Number(movementForm.product_id)
    );

    if (
      movementForm.movement_type === "receipt" &&
      selectedProduct?.expiry_tracked &&
      !movementForm.expiry_date
    ) {
      throw new Error("An expiry date is required for this product.");
    }

    const payload = {
      product_id: Number(movementForm.product_id),
      warehouse_id: Number(movementForm.warehouse_id),
      movement_type: movementForm.movement_type,
      quantity,
      reference: movementForm.reference.trim() || "",
      expiry_date: movementForm.expiry_date || null,
    };

    const response = await fetch(`${API}/api/inventory/movements`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${token}`,
        Accept: "application/json",
      },
      body: JSON.stringify(payload),
    });

    const data = await response.json();

    if (response.status === 401) {
      throw new Error("Your session has expired. Please sign in again.");
    }

    if (!response.ok) {
      const detail = Array.isArray(data.detail)
        ? data.detail.map((item) => item.msg).join(", ")
        : data.detail;

      throw new Error(detail || "Could not record stock movement.");
    }

    // Refresh inventory balances and low-stock information.
    const headers = {
      Authorization: `Bearer ${token}`,
      Accept: "application/json",
    };

    const [balancesResponse, lowStockResponse] = await Promise.all([
      fetch(`${API}/api/inventory/balances`, { headers }),
      fetch(`${API}/api/inventory/low-stock`, { headers }),
    ]);

    if (!balancesResponse.ok || !lowStockResponse.ok) {
      throw new Error(
        "Movement was saved, but inventory refresh failed. Reload the dashboard."
      );
    }

    const [updatedBalances, updatedLowStock] = await Promise.all([
      balancesResponse.json(),
      lowStockResponse.json(),
    ]);

    setBalances(updatedBalances);
    setLowStock(updatedLowStock);
    setMovementForm(EMPTY_MOVEMENT);

    setMovementMessage({
      type: "success",
      text: "Stock movement recorded successfully. Inventory has been updated.",
    });
  } catch (err) {
    setMovementMessage({
      type: "error",
      text: err.message || "Unable to record stock movement.",
    });
  } finally {
    setMovementLoading(false);
  }
}

async function handleAskAI(event) {
  event.preventDefault();

  if (!aiQuestion.trim()) {
    setAiError("Please enter a question.");
    return;
  }

  setAiLoading(true);
  setAiError("");
  setAiAnswer("");

  try {
    const response = await fetch(`${API}/api/ai/ask`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${token}`,
        Accept: "application/json",
      },
      body: JSON.stringify({
        question: aiQuestion.trim(),
      }),
    });

    const data = await response.json();

    if (response.status === 401) {
      throw new Error("Your session has expired. Please sign in again.");
    }

    if (!response.ok) {
      const detail = Array.isArray(data.detail)
        ? data.detail.map((item) => item.msg).join(", ")
        : data.detail;

      throw new Error(detail || "The AI assistant could not process your question.");
    }

    setAiAnswer(data.answer || "The AI returned an empty response.");
  } catch (err) {
    setAiError(err.message || "Unable to connect to the AI assistant.");
  } finally {
    setAiLoading(false);
  }
}

  if (checkingSession) {
    return (
      <div className="loading-screen">
        <div className="loading-card">
          <div className="brand-mark">M</div>
          <h2>MedSupply AI</h2>
          <p>Restoring your secure session...</p>
        </div>
      </div>
    );
  }

  if (!token || !user) {
    return (
      <div className="login-page">
        <form className="login-card" onSubmit={handleLogin}>
          <div className="brand-mark">M</div>

          <p className="eyebrow">HEALTHCARE OPERATIONS</p>
          <h1>Welcome back</h1>

          <p className="muted">
            Sign in to manage healthcare inventory and operational activity.
          </p>

          <label htmlFor="email">Email address</label>
          <input
            id="email"
            type="email"
            value={email}
            onChange={(event) => setEmail(event.target.value)}
            placeholder="Enter your email"
            autoComplete="username"
            required
          />

          <label htmlFor="password">Password</label>
          <input
            id="password"
            type="password"
            value={password}
            onChange={(event) => setPassword(event.target.value)}
            placeholder="Enter your password"
            autoComplete="current-password"
            required
          />

          {error && <div className="alert error">{error}</div>}

          <button
            className="primary-button full-button"
            type="submit"
            disabled={loading}
          >
            {loading ? "Signing in..." : "Sign in to dashboard"}
          </button>

          <p className="login-footer">
            Secure inventory access · MedSupply AI
          </p>
        </form>
      </div>
    );
  }

  return (
    <div className="dashboard-layout">
      <aside className="sidebar">
        <div className="sidebar-brand">
          <div className="brand-mark">M</div>
          <div>
            <h2>MedSupply AI</h2>
            <span>Healthcare operations</span>
          </div>
        </div>

        <p className="sidebar-section-label">WORKSPACE</p>

        <nav className="sidebar-nav">
          <a className="nav-link active" href="#overview">
            <span>▦</span> Overview
          </a>

          <a className="nav-link" href="#products">
            <span>▤</span> Products
          </a>

          <a className="nav-link" href="#inventory">
            <span>▥</span> Inventory
          </a>

          <a className="nav-link" href="#procurement">
            <span>⇄</span> Procurement
          </a>

          <a className="nav-link" href="#warehouse-management">
            <span>▦</span> Warehouses
          </a>

          <a className="nav-link" href="#stock-movements">
            <span>⇄</span> Stock Movements
          </a>

          <a className="nav-link" href="#ai-assistant">
            <span>✦</span> AI Assistant
          </a>
        </nav>

        <div className="sidebar-bottom">
          <div className="connection-indicator">
            <span className={health ? "online-dot" : "offline-dot"} />

            <div>
              <strong>Backend connection</strong>
              <small>{health ? "API connected" : "API unavailable"}</small>
            </div>
          </div>

          <div className="profile-card">
            <div className="avatar">
              {user.full_name?.charAt(0)?.toUpperCase() || "U"}
            </div>

            <div className="profile-info">
              <strong>{user.full_name}</strong>
              <small>{user.role}</small>
            </div>

            <button
              className="logout-icon"
              onClick={signOut}
              title="Sign out"
              aria-label="Sign out"
            >
              ↗
            </button>
          </div>
        </div>
      </aside>

      <main className="main-content">
        <header className="topbar">
          <div>
            <div className="breadcrumb">OPERATIONS / OVERVIEW</div>
            <h1>Dashboard</h1>
            <p>
              Signed in as {user.full_name} · {user.role}
            </p>
          </div>

          <div className="topbar-actions">
            <a
              className="secondary-button"
              href={`${API}/docs`}
              target="_blank"
              rel="noreferrer"
            >
              API documentation ↗
            </a>

            <button className="secondary-button" onClick={signOut}>
              Sign out
            </button>
          </div>
        </header>

        <section className="welcome-banner">
          <div>
            <span className="welcome-tag">MEDICAL SUPPLY MANAGEMENT</span>

            <h2>Welcome, {user.full_name}</h2>

            <p>
              Manage medical supplies, monitor inventory levels, and keep
              healthcare operations organized from one workspace.
            </p>
          </div>

          <div className="welcome-icon">✚</div>
        </section>

        <section className="section-block" id="overview">
          <div className="section-title">
            <div>
              <h2>System overview</h2>
              <p>Your live operational summary.</p>
            </div>
          </div>

          <div className="stats-grid">
            <article className="stat-card">
              <div className="stat-top">
                <span className="stat-icon blue">⌁</span>
                <span className="stat-caption">SYSTEM STATUS</span>
              </div>

              <h3>{health ? "Connected" : "Unavailable"}</h3>
              <p>Backend API connection</p>
            </article>

            <article className="stat-card">
              <div className="stat-top">
                <span className="stat-icon purple">▤</span>
                <span className="stat-caption">CATALOGUE</span>
              </div>

              <h3>{products.length}</h3>
              <p>Registered products</p>
            </article>

            <article className="stat-card">
              <div className="stat-top">
                <span className="stat-icon green">▦</span>
                <span className="stat-caption">FACILITIES</span>
              </div>

              <h3>{warehouses.length}</h3>
              <p>Registered warehouses</p>
            </article>

            <article className="stat-card">
              <div className="stat-top">
                <span className="stat-icon orange">!</span>
                <span className="stat-caption">ATTENTION</span>
              </div>

              <h3>{lowStock.length}</h3>
              <p>Low-stock products</p>
            </article>
          </div>
        </section>

        <section className="section-block" id="products">
          <div className="section-title">
            <div>
              <h2>Product management</h2>
              <p>Register and maintain your medical supply catalogue.</p>
            </div>
          </div>

          <div className="product-section">
            <div className="section-title product-title">
              <div>
                <span className="section-kicker">PRODUCT REGISTRATION</span>
                <h2>Add a new medical supply</h2>
                <p>Enter the product details below to add it to your catalogue.</p>
              </div>

              <div className="form-icon">＋</div>
            </div>

            {canWriteInventory ? (
            <form className="product-form" onSubmit={handleCreateProduct}>
              <div className="form-grid">
                <div className="form-field">
                  <label htmlFor="sku">Product SKU *</label>
                  <input
                    id="sku"
                    name="sku"
                    value={productForm.sku}
                    onChange={updateProductField}
                    placeholder="e.g. MED-001"
                    maxLength={64}
                    required
                  />
                  <small>Unique product identification code.</small>
                </div>

                <div className="form-field">
                  <label htmlFor="name">Product name *</label>
                  <input
                    id="name"
                    name="name"
                    value={productForm.name}
                    onChange={updateProductField}
                    placeholder="e.g. Surgical Gloves"
                    maxLength={200}
                    required
                  />
                </div>

                <div className="form-field">
                  <label htmlFor="category">Category *</label>
                  <input
                    id="category"
                    name="category"
                    value={productForm.category}
                    onChange={updateProductField}
                    placeholder="e.g. Protective Equipment"
                    maxLength={100}
                    required
                  />
                </div>

                <div className="form-field">
                  <label htmlFor="unit">Measurement unit *</label>
                  <select
                    id="unit"
                    name="unit"
                    value={productForm.unit}
                    onChange={updateProductField}
                    required
                  >
                    <option value="Piece">Piece</option>
                    <option value="Box">Box</option>
                    <option value="Pack">Pack</option>
                    <option value="Bottle">Bottle</option>
                    <option value="Carton">Carton</option>
                    <option value="Pair">Pair</option>
                    <option value="Vial">Vial</option>
                    <option value="Set">Set</option>
                  </select>
                </div>

                <div className="form-field">
                  <label htmlFor="unit_cost_cents">
                    Unit cost (cents) *
                  </label>
                  <input
                    id="unit_cost_cents"
                    name="unit_cost_cents"
                    type="number"
                    min="0"
                    step="1"
                    value={productForm.unit_cost_cents}
                    onChange={updateProductField}
                    required
                  />
                  <small>1500 cents = 15.00 in the currency used.</small>
                </div>

                <div className="form-field">
                  <label htmlFor="reorder_level">Reorder level *</label>
                  <input
                    id="reorder_level"
                    name="reorder_level"
                    type="number"
                    min="0"
                    step="1"
                    value={productForm.reorder_level}
                    onChange={updateProductField}
                    required
                  />
                  <small>Minimum stock level before replenishment.</small>
                </div>
              </div>

              <div className="expiry-option">
                <label className="checkbox-label">
                  <input
                    type="checkbox"
                    name="expiry_tracked"
                    checked={productForm.expiry_tracked}
                    onChange={updateProductField}
                  />

                  <span>
                    <strong>Track product expiry dates</strong>
                    <small>
                      Enable expiry-date tracking for this product.
                    </small>
                  </span>
                </label>
              </div>

              <div className="form-actions">
                <button
                  type="button"
                  className="secondary-button"
                  onClick={() => {
                    setProductForm(EMPTY_PRODUCT);
                    setProductMessage({ type: "", text: "" });
                  }}
                >
                  Clear form
                </button>

                <button
                  type="submit"
                  className="primary-button submit-product"
                  disabled={productLoading}
                >
                  {productLoading ? "Registering..." : "＋ Register product"}
                </button>
              </div>

              {productMessage.text && (
                <div className={`alert ${productMessage.type}`}>
                  {productMessage.text}
                </div>
              )}
            </form>
            ) : (
              <div className="alert">
                You have read-only access. Product registration is restricted to authorized staff.
              </div>
            )}
          </div>
        </section>


<section className="section-block" id="warehouse-management">
  <div className="product-section">
    <div className="section-title product-title">
      <div>
        <span className="section-kicker">WAREHOUSE OPERATIONS</span>
        <h2>Warehouse Management</h2>
        <p>Register and manage your medical supply storage locations.</p>
      </div>

      <div className="form-icon">▦</div>
    </div>

  {canWriteInventory ? (
    <form
      className="product-form"
      onSubmit={handleCreateWarehouse}
    >
      <div className="form-grid">
        <div className="form-field">
          <label htmlFor="warehouse-code">Warehouse Code *</label>
          <input
            id="warehouse-code"
            type="text"
            placeholder="e.g. WH-001"
            value={warehouseForm.code}
            onChange={(e) =>
              setWarehouseForm({
                ...warehouseForm,
                code: e.target.value,
              })
            }
            required
            maxLength={32}
          />
          <small>A unique identifier for this warehouse.</small>
        </div>

        <div className="form-field">
          <label htmlFor="warehouse-name">Warehouse Name *</label>
          <input
            id="warehouse-name"
            type="text"
            placeholder="e.g. Nairobi Central Store"
            value={warehouseForm.name}
            onChange={(e) =>
              setWarehouseForm({
                ...warehouseForm,
                name: e.target.value,
              })
            }
            required
            maxLength={200}
          />
          <small>The official name of the storage facility.</small>
        </div>

        <div className="form-field">
          <label htmlFor="warehouse-location">Location</label>
          <input
            id="warehouse-location"
            type="text"
            placeholder="e.g. Nairobi, Kenya"
            value={warehouseForm.location}
            onChange={(e) =>
              setWarehouseForm({
                ...warehouseForm,
                location: e.target.value,
              })
            }
            maxLength={200}
          />
          <small>Physical location or address.</small>
        </div>
      </div>

      <div className="form-actions">
        <button
          type="button"
          className="secondary-button"
          onClick={() => {
            setWarehouseForm(EMPTY_WAREHOUSE);
            setWarehouseMessage("");
          }}
        >
          Clear form
        </button>

        <button
          type="submit"
          className="primary-button submit-product"
          disabled={warehouseLoading}
        >
          {warehouseLoading ? "Registering..." : "+ Register Warehouse"}
        </button>
      </div>

      {warehouseMessage && (
        <div
          className={`alert ${
            warehouseMessage.includes("successfully")
              ? "success"
              : "error"
          }`}
        >
          {warehouseMessage}
        </div>
      )}
    </form>
    ) : (
      <div className="alert">
        You have read-only access. Warehouse registration is restricted to authorized staff.
      </div>
    )}
  </div>

  <div className="section-title" style={{ marginTop: "25px" }}>
    <div>
      <h2>Registered Warehouses</h2>
      <p>All warehouse locations currently in your system.</p>
    </div>

    <span className="count-label">
      {warehouses.length} Warehouses
    </span>
  </div>

  <div className="table-card">
    {warehouses.length === 0 ? (
      <div className="empty-state">
        <div className="empty-icon">▦</div>
        <h3>No warehouses registered</h3>
        <p>Use the registration form above to add your first warehouse.</p>
      </div>
    ) : (
      <div className="table-scroll">
        <table>
          <thead>
            <tr>
              <th>Warehouse Code</th>
              <th>Warehouse Name</th>
              <th>Location</th>
              <th>Status</th>
            </tr>
          </thead>

          <tbody>
            {warehouses.map((warehouse) => (
              <tr key={warehouse.id}>
                <td><strong>{warehouse.code}</strong></td>
                <td>{warehouse.name}</td>
                <td>{warehouse.location || "Not specified"}</td>
                <td>
                  <span className="pill yes">Registered</span>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    )}
  </div>
</section>

<section className="section-block" id="stock-movements">
  <div className="section-title">
    <div>
      <h2>Stock Movement Management</h2>
      <p>Record stock receipts, issues, and inventory adjustments.</p>
    </div>
  </div>

  <div className="product-section">
    <div className="section-title product-title">
      <div>
        <span className="section-kicker">INVENTORY OPERATIONS</span>
        <h2>Record a stock movement</h2>
        <p>
          Select a product and warehouse, then record the inventory transaction.
        </p>
      </div>

      <div className="form-icon">⇄</div>
    </div>

    {!canWriteInventory ? (
  <div className="alert">
    You have read-only access. Contact an administrator for inventory changes.
  </div>
) : products.length === 0 || warehouses.length === 0 ? (
      <div className="alert error">
        Register at least one product and one warehouse before recording stock movements.
      </div>
    ) : (
      <form className="product-form" onSubmit={handleCreateMovement}>
        <div className="form-grid">
          <div className="form-field">
            <label htmlFor="movement-product">Product *</label>
            <select
              id="movement-product"
              value={movementForm.product_id}
              onChange={(e) =>
                setMovementForm({
                  ...movementForm,
                  product_id: e.target.value,
                  expiry_date: "",
                })
              }
              required
            >
              <option value="">Select a product</option>
              {products.map((product) => (
                <option key={product.id} value={product.id}>
                  {product.sku} - {product.name}
                </option>
              ))}
            </select>
          </div>

          <div className="form-field">
            <label htmlFor="movement-warehouse">Warehouse *</label>
            <select
              id="movement-warehouse"
              value={movementForm.warehouse_id}
              onChange={(e) =>
                setMovementForm({
                  ...movementForm,
                  warehouse_id: e.target.value,
                })
              }
              required
            >
              <option value="">Select a warehouse</option>
              {warehouses.map((warehouse) => (
                <option key={warehouse.id} value={warehouse.id}>
                  {warehouse.code} - {warehouse.name}
                </option>
              ))}
            </select>
          </div>

          <div className="form-field">
            <label htmlFor="movement-type">Movement type *</label>
            <select
              id="movement-type"
              value={movementForm.movement_type}
              onChange={(e) =>
                setMovementForm({
                  ...movementForm,
                  movement_type: e.target.value,
                  quantity: "1",
                  expiry_date: "",
                })
              }
              required
            >
              <option value="receipt">Stock Receipt</option>
              <option value="issue">Stock Issue</option>
              <option value="adjustment">Stock Adjustment</option>
            </select>
            <small>
              Receipt adds stock; issue removes stock; adjustment changes the balance.
            </small>
          </div>

          <div className="form-field">
            <label htmlFor="movement-quantity">Quantity *</label>
            <input
              id="movement-quantity"
              type="number"
              step="1"
              value={movementForm.quantity}
              onChange={(e) =>
                setMovementForm({
                  ...movementForm,
                  quantity: e.target.value,
                })
              }
              required
            />
            <small>
              {movementForm.movement_type === "adjustment"
                ? "Use a positive or negative number to adjust stock."
                : "Enter a positive whole number."}
            </small>
          </div>

          <div className="form-field">
            <label htmlFor="movement-reference">Reference</label>
            <input
              id="movement-reference"
              type="text"
              maxLength={120}
              placeholder="e.g. PO-2026-001"
              value={movementForm.reference}
              onChange={(e) =>
                setMovementForm({
                  ...movementForm,
                  reference: e.target.value,
                })
              }
            />
            <small>Optional purchase order or transaction reference.</small>
          </div>

          {movementForm.movement_type === "receipt" &&
            products.find(
              (product) =>
                product.id === Number(movementForm.product_id)
            )?.expiry_tracked && (
              <div className="form-field">
                <label htmlFor="movement-expiry">Expiry date *</label>
                <input
                  id="movement-expiry"
                  type="date"
                  value={movementForm.expiry_date}
                  onChange={(e) =>
                    setMovementForm({
                      ...movementForm,
                      expiry_date: e.target.value,
                    })
                  }
                  required
                />
                <small>Required for expiry-tracked products.</small>
              </div>
            )}
        </div>

        <div className="form-actions">
          <button
            type="button"
            className="secondary-button"
            onClick={() => {
              setMovementForm(EMPTY_MOVEMENT);
              setMovementMessage({ type: "", text: "" });
            }}
          >
            Clear form
          </button>

          <button
            type="submit"
            className="primary-button submit-product"
            disabled={movementLoading}
          >
            {movementLoading ? "Recording..." : "＋ Record Movement"}
          </button>
        </div>

        {movementMessage.text && (
          <div className={`alert ${movementMessage.type}`}>
            {movementMessage.text}
          </div>
        )}
      </form>
    )}
  </div>
</section>

        <section className="section-block">
          <div className="section-title">
            <div>
              <h2>Product catalogue</h2>
              <p>All medical supplies registered in the system.</p>
            </div>

            <span className="count-label">
              {products.length} PRODUCTS
            </span>
          </div>

          <div className="table-card">
            {products.length === 0 ? (
              <div className="empty-state">
                <div className="empty-icon">▤</div>
                <h3>Your catalogue is empty</h3>
                <p>
                  Register your first medical supply using the form above.
                </p>

                <a href="#products" className="primary-button">
                  Add your first product
                </a>
              </div>
            ) : (
              <div className="table-scroll">
                <table>
                  <thead>
                    <tr>
                      <th>SKU</th>
                      <th>Product name</th>
                      <th>Category</th>
                      <th>Unit</th>
                      <th>Unit cost</th>
                      <th>Reorder level</th>
                      <th>Expiry tracking</th>
                    </tr>
                  </thead>

                  <tbody>
                    {products.map((product) => (
                      <tr key={product.id}>
                        <td><strong>{product.sku}</strong></td>
                        <td>{product.name}</td>
                        <td>{product.category}</td>
                        <td>{product.unit}</td>
                        <td>{(product.unit_cost_cents / 100).toFixed(2)}</td>
                        <td>{product.reorder_level}</td>
                        <td>
                          <span
                            className={`pill ${
                              product.expiry_tracked ? "yes" : "no"
                            }`}
                          >
                            {product.expiry_tracked ? "Tracked" : "Not tracked"}
                          </span>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </div>
        </section>

        <section className="section-block" id="inventory">
          <div className="section-title">
            <div>
              <h2>Inventory balances</h2>
              <p>Current stock by product and warehouse.</p>
            </div>
          </div>

          <div className="table-card">
            {balances.length === 0 ? (
              <div className="simple-empty">
                <div className="empty-icon">▦</div>
                <div>
                  <strong>No inventory balances yet</strong>
                  <p>Stock balances will appear after recording stock movements.</p>
                </div>
              </div>
            ) : (
              <div className="table-scroll">
                <table>
                  <thead>
                    <tr>
                      <th>Product SKU</th>
                      <th>Warehouse</th>
                      <th>Quantity on hand</th>
                    </tr>
                  </thead>

                  <tbody>
                    {balances.map((item, index) => (
                      <tr
                        key={`${item.product_id}-${item.warehouse_id}-${index}`}
                      >
                        <td><strong>{item.product_sku}</strong></td>
                        <td>{item.warehouse_code}</td>
                        <td>{item.quantity_on_hand}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </div>
        </section>

        <section className="section-block" id="ai-assistant">
  <div className="section-title">
    <div>
      <h2>AI Inventory Assistant</h2>
      <p>
        Ask questions about inventory levels, stock availability,
        and replenishment priorities.
      </p>
    </div>
  </div>

  <div className="ai-assistant-card">
    <div className="ai-assistant-header">
      <div className="ai-assistant-icon">✦</div>

      <div>
        <h3>MedSupply AI Assistant</h3>
        <p>Intelligent inventory insights powered by AI</p>
      </div>

      <span className="ai-status">
        <span className="online-dot"></span>
        Ready
      </span>
    </div>

    <div className="ai-suggestions">
      <p>Try asking:</p>

      <button
        type="button"
        onClick={() =>
          setAiQuestion(
            "Summarize my current inventory and identify products that need replenishment."
          )
        }
      >
        Summarize my inventory
      </button>

      <button
        type="button"
        onClick={() =>
          setAiQuestion(
            "Which products currently need replenishment?"
          )
        }
      >
        Identify low-stock products
      </button>

      <button
        type="button"
        onClick={() =>
          setAiQuestion(
            "How is stock distributed across my warehouses?"
          )
        }
      >
        Analyze warehouse stock
      </button>
    </div>

    <form className="ai-question-form" onSubmit={handleAskAI}>
      <label htmlFor="ai-question">Ask your inventory question</label>

      <textarea
        id="ai-question"
        value={aiQuestion}
        onChange={(event) => setAiQuestion(event.target.value)}
        placeholder="e.g. Which products should I prioritize for replenishment?"
        rows={4}
        maxLength={2000}
        required
      />

      <div className="ai-form-footer">
        <small>AI responses are based on available inventory records.</small>

        <button
          type="submit"
          className="primary-button"
          disabled={aiLoading || !aiQuestion.trim()}
        >
          {aiLoading ? "Analyzing..." : "✦ Ask AI"}
        </button>
      </div>
    </form>

    {aiError && (
      <div className="alert error">
        {aiError}
      </div>
    )}

    {aiLoading && (
      <div className="ai-loading">
        <span className="online-dot"></span>
        Analyzing your inventory data...
      </div>
    )}

    {aiAnswer && (
      <div className="ai-answer">
        <div className="ai-answer-heading">
          <span>✦</span>
          <strong>AI Analysis</strong>
        </div>

        <div className="ai-answer-content">
          {aiAnswer}
        </div>
      </div>
    )}
  </div>
</section>

        <section className="section-block" id="procurement">
          <div className="section-title">
            <div>
              <h2>Low-stock monitoring</h2>
              <p>Products that have reached their reorder levels.</p>
            </div>

            <span className="count-label">
              {lowStock.length} NEED ATTENTION
            </span>
          </div>

          <div className="table-card">
            {lowStock.length === 0 ? (
              <div className="simple-empty">
                <div className="success-check">✓</div>
                <div>
                  <strong>No low-stock products</strong>
                  <p>No products are currently at or below their reorder levels.</p>
                </div>
              </div>
            ) : (
              <div className="table-scroll">
                <table>
                  <thead>
                    <tr>
                      <th>Product</th>
                      <th>SKU</th>
                      <th>Quantity on hand</th>
                      <th>Reorder level</th>
                      <th>Status</th>
                    </tr>
                  </thead>

                  <tbody>
                    {lowStock.map((item) => (
                      <tr key={item.product_id}>
                        <td><strong>{item.name}</strong></td>
                        <td>{item.sku}</td>
                        <td>{item.on_hand}</td>
                        <td>{item.reorder_level}</td>
                        <td>
                          <span className="pill warning">Reorder required</span>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </div>
        </section>

        <footer className="dashboard-footer">
          <span>MedSupply AI</span>
          <span>Healthcare inventory management · {new Date().getFullYear()}</span>
        </footer>
      </main>
    </div>
  );
}

export default App;
