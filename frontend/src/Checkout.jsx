import ProductImage from "./ProductImage";
import { useEffect, useState } from "react";
import { apiRequest, apiPost } from "./api";

export default function Checkout() {
  const [checkout, setCheckout] = useState(null);
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState("");
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");
  const [recommendations, setRecommendations] = useState(null);

  useEffect(() => {
    const controller = new AbortController();

    async function loadCheckout() {
      try {
        const data = await apiRequest("/api/checkout/", {
          signal: controller.signal,
        });

        if (!Array.isArray(data.items)) {
          throw new Error("Checkout could not be displayed.");
        }

        if (!controller.signal.aborted) {
          setCheckout(data);
        }
      } catch (err) {
        if (!controller.signal.aborted) {
          setError(err.message);
        }
      } finally {
        if (!controller.signal.aborted) {
          setLoading(false);
        }
      }
    }

    loadCheckout();

    return () => controller.abort();
  }, []);

  async function suggestProducts() {
    if (busy) {
      return;
    }

    setBusy("suggestions");
    setError("");
    setMessage("");
    setRecommendations(null);

    try {
      // Refresh the cart before asking for suggestions.
      const latest = await apiRequest("/api/checkout/");
      setCheckout(latest);

      if (!latest.items.length) {
        throw new Error("Add a product to your cart first.");
      }

      if (latest.stock_problem) {
        throw new Error("Please fix the stock issues in your cart first.");
      }

      const data = await apiPost("/api/checkout/suggestions/");

      if (!Array.isArray(data.recommendations)) {
        throw new Error("The suggestions could not be displayed.");
      }

      setRecommendations(data.recommendations);
    } catch (err) {
      setError(err.message || "Unable to generate suggestions.");
    } finally {
      setBusy("");
    }
  }

  async function addProduct(productId) {
    if (busy) {
      return;
    }

    setBusy(productId);
    setError("");
    setMessage("");

    try {
      const cart = await apiPost(
        `/api/cart/add/${encodeURIComponent(productId)}/`
      );

      // Update the summary from the server's cart response.
      setCheckout({
        ...cart,
        stock_problem: cart.items.some(
          (item) => !item.stock_available
        ),
      });

      // Previous suggestions were based on the old cart.
      setRecommendations(null);
      setMessage(cart.message || "Your cart was updated.");
    } catch (err) {
      setError(err.message || "Unable to add this product.");
    } finally {
      setBusy("");
    }
  }

  return (
    <main>
      <nav aria-label="Main navigation">
        <a href="/">SmartShop home</a>
        <a href="/#search-heading">Search products</a>
        <a href="/#assistant-heading">Shopping assistant</a>
        <a href="/cart/">Your cart</a>
      </nav>

      <section>
        <h1>Demo checkout</h1>

        <p className="notice">
          Review your cart below. This demonstration does not place an
          order, reserve stock or take payment.
        </p>

        {loading && <p role="status">Loading checkout…</p>}

        {error && (
          <p className="error" role="alert">{error}</p>
        )}

        {message && (
          <p className="notice" role="status">{message}</p>
        )}

        {checkout && (
          checkout.items.length > 0 ? (
            <>
              <h2>Cart summary</h2>

              <div className="product-grid">
                {checkout.items.map((item) => (
                  <article
                    className="product-card"
                    key={item.product.id}
                  >
                    <ProductImage product={item.product} />
                    <h3>
                      <a
                        href={`/products/${encodeURIComponent(item.product.id)}/`}
                      >
                        {item.product.name}
                      </a>
                    </h3>

                    <p>
                      Unit price: S$
                      {Number(item.product.price).toFixed(2)}
                    </p>

                    <p>Quantity: {item.quantity}</p>

                    <p className="price">
                      Subtotal: S${Number(item.subtotal).toFixed(2)}
                    </p>

                    {!item.stock_available && (
                      <p className="error">
                        This quantity is no longer available.
                        Please edit your cart.
                      </p>
                    )}
                  </article>
                ))}
              </div>

              <p className="price">
                Product total: S${Number(checkout.total).toFixed(2)}
              </p>

              {checkout.stock_problem ? (
                <p className="error">
                  Please fix the stock issues in your cart.
                </p>
              ) : (
                <p>
                  All listed quantities are currently available.
                  Stock is not reserved.
                </p>
              )}

              <a href="/cart/">Edit your cart</a>
            </>
          ) : (
            <>
              <p>Your cart is empty.</p>
              <a href="/">Browse the product catalogue</a>
            </>
          )
        )}
      </section>

      {checkout &&
        checkout.items.length > 0 &&
        !checkout.stock_problem && (
          <section aria-labelledby="suggestions-heading">
            <h2 id="suggestions-heading">
              Optional products for your cart
            </h2>

            <p>
              Get AI suggestions based on the products already in your cart.
            </p>

            <button
              onClick={suggestProducts}
              disabled={Boolean(busy)}
            >
              {busy === "suggestions"
                ? "Finding products…"
                : "Suggest additional products"}
            </button>

            {busy && (
              <p role="status">
                {busy === "suggestions"
                  ? "Generating suggestions…"
                  : "Adding product…"}
              </p>
            )}

            <div aria-live="polite">
              {recommendations !== null && (
                recommendations.length > 0 ? (
                  <div className="product-grid">
                    {recommendations.map((item) => (
                      <article
                        className="product-card"
                        key={item.product.id}
                      >
                        <ProductImage product={item.product} />
                        <h3>
                          <a
                            href={`/products/${encodeURIComponent(item.product.id)}/`}
                          >
                            {item.product.name}
                          </a>
                        </h3>

                        <p className="category">
                          {item.product.category}
                        </p>

                        <p>{item.product.description}</p>

                        <p className="price">
                          S${Number(item.product.price).toFixed(2)}
                        </p>

                        <p className="notice">
                          <strong>Why this product: </strong>
                          {item.reason}
                        </p>

                        <button
                          onClick={() => addProduct(item.product.id)}
                          disabled={Boolean(busy)}
                        >
                          {busy === item.product.id
                            ? "Adding…"
                            : "Add to cart"}
                        </button>
                      </article>
                    ))}
                  </div>
                ) : (
                  <p>No additional in-stock products were found.</p>
                )
              )}
            </div>

            <p className="notice">
              AI-generated suggestions are optional. Suggested products
              are not included in your total unless you add them to your
              cart.
            </p>
          </section>
        )}
    </main>
  );
}