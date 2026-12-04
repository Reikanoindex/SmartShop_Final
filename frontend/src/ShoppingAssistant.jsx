import ProductImage from "./ProductImage";
import { useState } from "react";

async function readResponse(response) {
  const contentType = response.headers.get("content-type") || "";

  if (!contentType.includes("application/json")) {
    throw new Error(
      `Unexpected server response (${response.status}). Check the Django terminal.`
    );
  }

  const data = await response.json();

  if (!response.ok) {
    throw new Error(data.error || "Unable to complete your request.");
  }

  return data;
}

export default function ShoppingAssistant() {
  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState("");
  const [products, setProducts] = useState([]);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  async function handleSubmit(event) {
    event.preventDefault();

    const text = question.trim();

    if (!text || busy) {
      return;
    }

    setBusy(true);
    setError("");
    setAnswer("");
    setProducts([]);

    try {
      const csrfResponse = await fetch("/api/csrf/", {
        credentials: "same-origin",
      });

      const csrfData = await readResponse(csrfResponse);

      if (typeof csrfData.csrfToken !== "string") {
        throw new Error("Please refresh the page and try again.");
      }

      const response = await fetch("/api/assistant/", {
        method: "POST",
        credentials: "same-origin",
        headers: {
          "Content-Type": "application/x-www-form-urlencoded",
          "X-CSRFToken": csrfData.csrfToken,
        },
        body: new URLSearchParams({ question: text }),
      });

      if (response.status === 403) {
        throw new Error("Please refresh the page and try again.");
      }

      const data = await readResponse(response);

      if (
        typeof data.answer !== "string" ||
        !Array.isArray(data.products)
      ) {
        throw new Error("The assistant's answer could not be displayed.");
      }

      setAnswer(data.answer);
      setProducts(data.products);
    } catch (err) {
      setError(err.message || "Something went wrong. Please try again.");
    } finally {
      setBusy(false);
    }
  }

  return (
    <section aria-labelledby="assistant-heading">
      <h2 id="assistant-heading">Shopping assistant</h2>

      <p>
        Ask about product details, prices, stock or customer reviews.
        Each question is answered separately.
      </p>

      <form onSubmit={handleSubmit}>
        <label htmlFor="assistant-question">Your question</label>

        <textarea
          id="assistant-question"
          value={question}
          onChange={(event) => setQuestion(event.target.value)}
          placeholder="Example: Is the Wireless Mouse in stock?"
          maxLength={500}
          rows={3}
          required
          disabled={busy}
        />

        <button
          type="submit"
          disabled={busy || !question.trim()}
        >
          {busy ? "Preparing answer…" : "Ask assistant"}
        </button>
      </form>

      {busy && (
        <p role="status">Checking catalogue information…</p>
      )}

      {error && (
        <p className="error" role="alert">{error}</p>
      )}

      <div aria-live="polite" aria-atomic="true">
        {answer && (
          <div className="assistant-answer">
            <h3>Answer</h3>
            <p>{answer}</p>
          </div>
        )}
      </div>

      {products.length > 0 && (
        <>
          <h3>Related products</h3>

          <div className="product-grid">
            {products.map((product) => (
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
              </article>
            ))}
          </div>
        </>
      )}

      <p className="notice">
        AI-generated answers may contain mistakes. Check product details
        before deciding. Some review feedback uses fictional samples.
      </p>
    </section>
  );
}