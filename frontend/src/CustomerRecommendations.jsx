import ProductImage from "./ProductImage";
import { useEffect, useState } from "react";
import { apiRequest, apiPost } from "./api";

function ProductLinks({ products }) {
  if (products.length === 0) {
    return <span>None recorded.</span>;
  }

  return (
    <ul>
      {products.map((product) => (
        <li key={product.id}>
          <a href={`/products/${encodeURIComponent(product.id)}/`}>
            {product.name}
          </a>
        </li>
      ))}
    </ul>
  );
}

export default function CustomerRecommendations() {
  const [customers, setCustomers] = useState([]);
  const [customerId, setCustomerId] = useState("");
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [recommendations, setRecommendations] = useState(null);

  useEffect(() => {
    const controller = new AbortController();

    async function loadCustomers() {
      try {
        const data = await apiRequest("/api/customers/", {
          signal: controller.signal,
        });

        if (!Array.isArray(data.customers)) {
          throw new Error("Customer profiles could not be displayed.");
        }

        if (!controller.signal.aborted) {
          setCustomers(data.customers);
          setCustomerId(data.customers[0]?.id || "");
        }
      } catch (err) {
        if (!controller.signal.aborted) {
          setError(err.message || "Unable to load customer profiles.");
        }
      } finally {
        if (!controller.signal.aborted) {
          setLoading(false);
        }
      }
    }

    loadCustomers();

    return () => controller.abort();
  }, []);

  const customer = customers.find((item) => item.id === customerId);

  async function generateRecommendations(event) {
    event.preventDefault();

    if (!customerId || busy) {
      return;
    }

    setBusy(true);
    setError("");
    setRecommendations(null);

    try {
      const data = await apiPost("/api/customer-recommendations/", {
        customer_id: customerId,
      });

      if (
        data.customer_id !== customerId ||
        !Array.isArray(data.recommendations)
      ) {
        throw new Error("The recommendations could not be displayed.");
      }

      setRecommendations(data.recommendations);
    } catch (err) {
      setError(err.message || "Unable to generate recommendations.");
    } finally {
      setBusy(false);
    }
  }

  return (
    <section aria-labelledby="recommendations-heading">
      <h2 id="recommendations-heading">Customer recommendations</h2>

      <p>
        Choose a demonstration customer profile to get suggestions based
        on their interests, budget and recorded product history.
      </p>

      {loading && <p role="status">Loading customer profiles…</p>}

      {error && <p className="error" role="alert">{error}</p>}

      {!loading && customers.length === 0 && !error && (
        <p>No customer profiles are available.</p>
      )}

      {customers.length > 0 && (
        <>
          <form onSubmit={generateRecommendations}>
            <label htmlFor="customer-profile">Customer profile</label>

            <div className="search-row">
              <select
                id="customer-profile"
                value={customerId}
                disabled={busy}
                onChange={(event) => {
                  setCustomerId(event.target.value);
                  setRecommendations(null);
                  setError("");
                }}
                style={{
                  padding: "12px",
                  font: "inherit",
                  maxWidth: "100%",
                }}
              >
                {customers.map((item) => (
                  <option key={item.id} value={item.id}>
                    {item.name} ({item.id})
                  </option>
                ))}
              </select>

              <button type="submit" disabled={busy || !customer}>
                {busy ? "Generating…" : "Suggest products"}
              </button>
            </div>
          </form>

          {customer && (
            <div className="notice">
              <h3>{customer.name}</h3>

              <p>
                Interests: {customer.interests.length > 0
                  ? customer.interests.join(", ")
                  : "None recorded"}
              </p>

              <p>
                Maximum price per product:
                {" "}S${Number(customer.budget).toFixed(2)}
              </p>

              <p><strong>Purchased products</strong></p>
              <ProductLinks products={customer.purchased_products} />

              <p><strong>Viewed products</strong></p>
              <ProductLinks products={customer.viewed_products} />
            </div>
          )}

          {busy && (
            <p role="status">Finding suitable products…</p>
          )}

          <div aria-live="polite">
            {recommendations !== null && (
              <>
                <h3>Suggested products</h3>

                {recommendations.length > 0 ? (
                  <div className="product-grid">
                    {recommendations.map(({ product, reason }) => (
                      <article className="product-card" key={product.id}>
                        <ProductImage product={product} />
                        <h3>
                          <a
                            href={`/products/${encodeURIComponent(product.id)}/`}
                          >
                            {product.name}
                          </a>
                        </h3>

                        <p className="category">{product.category}</p>
                        <p>{product.description}</p>
                        <p className="price">
                          S${Number(product.price).toFixed(2)}
                        </p>
                        <p>In stock: {product.stock}</p>

                        <p className="notice">
                          <strong>Why this product:</strong> {reason}
                        </p>
                      </article>
                    ))}
                  </div>
                ) : (
                  <p>No suitable products are currently available.</p>
                )}

                <p>
                  Suggestions exclude recorded purchases and include
                  in-stock products within the selected profile’s budget.
                  AI-generated reasons may contain mistakes.
                </p>
              </>
            )}
          </div>
        </>
      )}
    </section>
  );
}