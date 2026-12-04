import ProductImage from "./ProductImage";
import { useEffect, useState } from "react";
import { apiRequest, apiPost } from "./api";

export default function ProductDetails({ productId }) {
  const [details, setDetails] = useState(null);
  const [loading, setLoading] = useState(true);
  const [loadError, setLoadError] = useState("");
  const [busy, setBusy] = useState("");
  const [actionError, setActionError] = useState("");
  const [cartMessage, setCartMessage] = useState("");
  const [description, setDescription] = useState("");
  const [summary, setSummary] = useState(null);
  const [recommendations, setRecommendations] = useState(null);

  useEffect(() => {
    const controller = new AbortController();

    async function loadProduct() {
      try {
        const data = await apiRequest(
          `/api/products/${encodeURIComponent(productId)}/`,
          { signal: controller.signal }
        );

        if (!data.product || !Array.isArray(data.reviews)) {
          throw new Error("The product data could not be displayed.");
        }

        if (!controller.signal.aborted) {
          setDetails(data);

          // One event for this successful page load.
          const eventId = crypto.randomUUID();
          apiPost(
            `/api/products/${encodeURIComponent(productId)}/view/`,
            { event_id: eventId }
          ).catch(() => {
            // Analytics failure must not block product browsing.
          });
        }
      } catch (err) {
        if (!controller.signal.aborted) {
          setLoadError(err.message);
        }
      } finally {
        if (!controller.signal.aborted) {
          setLoading(false);
        }
      }
    }

    loadProduct();

    return () => controller.abort();
  }, [productId]);

  async function addToCart() {
    if (busy) {
      return;
    }

    setBusy("cart");
    setActionError("");
    setCartMessage("");

    try {
      const data = await apiPost(
        `/api/cart/add/${encodeURIComponent(productId)}/`
      );

      setCartMessage(data.message || "The product was added to your cart.");
    } catch (err) {
      setActionError(err.message || "Unable to add this product.");
    } finally {
      setBusy("");
    }
  }

  async function runAction(action) {
    if (busy) {
      return;
    }

    setBusy(action);
    setActionError("");

    try {
      const data = await apiPost(
        `/api/products/${encodeURIComponent(productId)}/ai/`,
        { action }
      );

      if (action === "description") {
        if (typeof data.description !== "string") {
          throw new Error("The description could not be displayed.");
        }

        setDescription(data.description);
      }

      if (action === "summary") {
        const result = data.review_summary;

        if (
          !result ||
          typeof result.summary !== "string" ||
          !Array.isArray(result.pros) ||
          !Array.isArray(result.cons)
        ) {
          throw new Error("The review summary could not be displayed.");
        }

        setSummary(result);
      }

      if (action === "recommendations") {
        if (!Array.isArray(data.recommendations)) {
          throw new Error("The suggestions could not be displayed.");
        }

        setRecommendations(data.recommendations);
      }
    } catch (err) {
      setActionError(err.message || "Please try again.");
    } finally {
      setBusy("");
    }
  }

  if (loading) {
    return (
      <main>
        <p role="status">Loading product…</p>
      </main>
    );
  }

  if (loadError) {
    return (
      <main>
        <a href="/">Back to SmartShop</a>
        <p className="error" role="alert">{loadError}</p>
      </main>
    );
  }

  const { product, reviews } = details;
  const attributes = Object.entries(product.attributes || {});

  return (
    <main>
      <nav aria-label="Main navigation">
        <a href="/">SmartShop home</a>
        <a href="/#search-heading">Search products</a>
        <a href="/#assistant-heading">Shopping assistant</a>
        <a href="/cart/">Your cart</a>
      </nav>

      <section>
        <h1>{product.name}</h1>
        <ProductImage product={product} />
        <p className="category">{product.category}</p>

        <h2>Original description</h2>
        <p>{product.description}</p>

        <p className="price">
          S${Number(product.price).toFixed(2)}
        </p>

        <p>In stock: {product.stock}</p>

        {attributes.length > 0 && (
          <>
            <h2>Product attributes</h2>
            <dl>
              {attributes.map(([name, value]) => (
                <div key={name}>
                  <dt><strong>{name}</strong></dt>
                  <dd>
                    {typeof value === "object"
                      ? JSON.stringify(value)
                      : String(value)}
                  </dd>
                </div>
              ))}
            </dl>
          </>
        )}
      </section>

      <section>
        <h2>Add to your cart</h2>

        <button
          onClick={addToCart}
          disabled={Boolean(busy) || product.stock <= 0}
        >
          {busy === "cart"
            ? "Adding…"
            : product.stock <= 0
              ? "Out of stock"
              : "Add to cart"}
        </button>

        {cartMessage && (
          <p className="notice" role="status">{cartMessage}</p>
        )}

        <p><a href="/cart/">View your cart</a></p>

        <p>
          Adding an item does not reserve stock.
          This is a demonstration cart.
        </p>
      </section>

      {busy && busy !== "cart" && (
        <p role="status">Generating AI content. Please wait…</p>
      )}

      {actionError && (
        <p className="error" role="alert">{actionError}</p>
      )}

      <section aria-labelledby="description-heading">
        <h2 id="description-heading">AI-generated description</h2>

        <p>
          Generate an alternative description using catalogue information
          and available review feedback. The original stays unchanged.
        </p>

        {details.has_sample_reviews && (
          <p className="notice">
            Review feedback includes fictional samples for demonstration.
          </p>
        )}

        <button
          onClick={() => runAction("description")}
          disabled={Boolean(busy)}
        >
          {busy === "description"
            ? "Generating…"
            : "Generate description"}
        </button>

        <div aria-live="polite">
          {description && (
            <div className="assistant-answer">
              <p>{description}</p>
            </div>
          )}
        </div>
      </section>

      <section aria-labelledby="reviews-heading">
        <h2 id="reviews-heading">Customer reviews</h2>
        <p>{details.review_count} reviews available.</p>

        {details.has_sample_reviews && (
          <p className="notice">
            Reviews marked “Fictional sample” are demonstration data.
          </p>
        )}

        {reviews.length > 0 ? (
          <>
            {reviews.map((review) => (
              <article className="product-card" key={review.id}>
                <h3>{review.reviewer_name}</h3>
                <p>Rating: {review.rating} out of 5</p>
                {review.is_sample && <p>Fictional sample</p>}
                <p>{review.comment}</p>
              </article>
            ))}

            <p>
              <button
                onClick={() => runAction("summary")}
                disabled={Boolean(busy)}
              >
                {busy === "summary"
                  ? "Summarising…"
                  : "Summarise reviews"}
              </button>
            </p>
          </>
        ) : (
          <p>No reviews are available for this product.</p>
        )}

        <div aria-live="polite">
          {summary && (
            <div className="assistant-answer">
              <h3>AI review summary</h3>
              <p>{summary.summary}</p>
              <p>Based on {summary.review_count} reviews.</p>
              <p>
                These are reviewer opinions
                {details.has_sample_reviews
                  ? ", including fictional samples."
                  : "."}
              </p>

              <h3>Pros mentioned</h3>
              {summary.pros.length > 0 ? (
                <ul>
                  {summary.pros.map((item, index) => (
                    <li key={index}>{item}</li>
                  ))}
                </ul>
              ) : (
                <p>No specific pros were stated.</p>
              )}

              <h3>Cons mentioned</h3>
              {summary.cons.length > 0 ? (
                <ul>
                  {summary.cons.map((item, index) => (
                    <li key={index}>{item}</li>
                  ))}
                </ul>
              ) : (
                <p>No specific cons were stated.</p>
              )}
            </div>
          )}
        </div>
      </section>

      <section aria-labelledby="related-heading">
        <h2 id="related-heading">You may also like</h2>

        <p>
          Get AI suggestions based on this product and our in-stock catalogue.
        </p>

        <button
          onClick={() => runAction("recommendations")}
          disabled={Boolean(busy)}
        >
          {busy === "recommendations"
            ? "Finding products…"
            : "Suggest related products"}
        </button>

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
                  </article>
                ))}
              </div>
            ) : (
              <p>No related in-stock products were found.</p>
            )
          )}
        </div>

        <p className="notice">
          AI-generated suggestions. Check product details before deciding.
        </p>
      </section>
    </main>
  );
}