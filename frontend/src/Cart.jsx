import ProductImage from "./ProductImage";
import { useEffect, useState } from "react";
import { apiRequest, apiPost } from "./api";

export default function Cart() {
  const [cart, setCart] = useState(null);
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");

  useEffect(() => {
    const controller = new AbortController();

    async function loadCart() {
      try {
        const data = await apiRequest("/api/cart/", {
          signal: controller.signal,
        });

        if (!Array.isArray(data.items)) {
          throw new Error("The cart could not be displayed.");
        }

        if (!controller.signal.aborted) {
          setCart(data);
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

    loadCart();

    return () => controller.abort();
  }, []);

  async function updateCart(action, productId) {
    if (busy) {
      return;
    }

    setBusy(true);
    setError("");
    setMessage("");

    try {
      const data = await apiPost(
        `/api/cart/${action}/${encodeURIComponent(productId)}/`
      );

      if (!Array.isArray(data.items)) {
        throw new Error("The updated cart could not be displayed.");
      }

      setCart(data);
      setMessage(data.message || "Your cart was updated.");
    } catch (err) {
      setError(err.message || "Unable to update your cart.");
    } finally {
      setBusy(false);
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
        <h1>Your cart</h1>

        <p className="notice">
          This is a demonstration cart. Items are not reserved
          and no payment is taken.
        </p>

        {loading && <p role="status">Loading your cart…</p>}
        {busy && <p role="status">Updating your cart…</p>}

        {error && (
          <p className="error" role="alert">{error}</p>
        )}

        {message && (
          <p className="notice" role="status">{message}</p>
        )}

        {cart && (
          cart.items.length > 0 ? (
            <>
              <div className="product-grid">
                {cart.items.map((item) => (
                  <article
                    className="product-card"
                    key={item.product.id}
                  >
                    <ProductImage product={item.product} />
                    <h2>
                      <a
                        href={`/products/${encodeURIComponent(item.product.id)}/`}
                      >
                        {item.product.name}
                      </a>
                    </h2>

                    <p className="category">
                      {item.product.category}
                    </p>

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
                        Remove the item and choose an available quantity.
                      </p>
                    )}

                    <div className="search-row">
                      <button
                        onClick={() => updateCart("add", item.product.id)}
                        disabled={
                          busy ||
                          item.quantity >= item.product.stock
                        }
                      >
                        Add one more
                      </button>

                      <button
                        onClick={() => updateCart("remove", item.product.id)}
                        disabled={busy}
                      >
                        Remove item
                      </button>
                    </div>
                  </article>
                ))}
              </div>

              <p className="price">
                Product total: S${Number(cart.total).toFixed(2)}
              </p>

              <p>Total quantity: {cart.quantity}</p>

              <div className="search-row">
                <a href="/">Continue shopping</a>
                <a href="/checkout/" className="checkout-button">Review demo checkout</a>
              </div>
            </>
          ) : (
            <>
              <p>Your cart is empty.</p>
              <a href="/">Browse the product catalogue</a>
            </>
          )
        )}
      </section>
    </main>
  );
}