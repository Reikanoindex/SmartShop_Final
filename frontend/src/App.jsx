import ProductImage from "./ProductImage";
import { useEffect, useState } from "react";
import ShoppingAssistant from "./ShoppingAssistant";
import CustomerRecommendations from "./CustomerRecommendations";
import { apiRequest, apiPost } from "./api";
import "./App.css";

function ProductCard({ product }) {
  return (
    <article className="product-card">
      <ProductImage product={product} />
      <h3>
        <a href={`/products/${encodeURIComponent(product.id)}/`}>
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
  );
}

function SmartSearch() {
  const [query, setQuery] = useState("");
  const [suggestions, setSuggestions] = useState([]);
  const [results, setResults] = useState([]);
  const [submittedQuery, setSubmittedQuery] = useState("");
  const [searched, setSearched] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    const text = query.trim();

    if (text.length < 2 || text.length > 100) {
      return;
    }

    const controller = new AbortController();

    const timer = setTimeout(async () => {
      try {
        const data = await apiRequest(
          `/api/autocomplete/?q=${encodeURIComponent(text)}`,
          { signal: controller.signal }
        );

        if (
          !controller.signal.aborted &&
          Array.isArray(data.suggestions)
        ) {
          setSuggestions(data.suggestions);
        }
      } catch {
        // Search remains available if autocomplete fails.
      }
    }, 250);

    return () => {
      clearTimeout(timer);
      controller.abort();
    };
  }, [query]);

  async function handleSearch(event) {
    event.preventDefault();

    const text = query.trim();

    if (!text || busy) {
      return;
    }

    setBusy(true);
    setError("");
    setResults([]);
    setSearched(false);
    setSuggestions([]);

    try {
      const data = await apiPost("/api/search/", { q: text });

      if (!Array.isArray(data.products)) {
        throw new Error("The search results could not be displayed.");
      }

      setResults(data.products);
      setSubmittedQuery(text);
      setSearched(true);
    } catch (err) {
      setError(err.message || "Unable to search. Please try again.");
    } finally {
      setBusy(false);
    }
  }

  return (
    <section aria-labelledby="search-heading">
      <h2 id="search-heading">Smart product search</h2>
      <p>Describe what you need and your price limit.</p>
      <p>Example: fitness products under $30</p>

      <form onSubmit={handleSearch}>
        <label htmlFor="product-search">Search products</label>

        <div className="search-row">
          <input
            id="product-search"
            type="search"
            value={query}
            onChange={(event) => {
              setQuery(event.target.value);
              setSuggestions([]);
            }}
            list="product-suggestions"
            maxLength={300}
            required
            disabled={busy}
          />

          <datalist id="product-suggestions">
            {suggestions.map((name) => (
              <option key={name} value={name} />
            ))}
          </datalist>

          <button
            type="submit"
            disabled={busy || !query.trim()}
          >
            {busy ? "Searching…" : "Search"}
          </button>
        </div>
      </form>

      {busy && <p role="status">Searching the catalogue…</p>}

      {error && (
        <p className="error" role="alert">{error}</p>
      )}

      <div aria-live="polite">
        {searched && (
          <>
            <h3>Results for “{submittedQuery}”</h3>

            <p>
              AI interprets your search. Results show matching in-stock
              products from our catalogue.
            </p>

            {results.length > 0 ? (
              <div className="product-grid">
                {results.map((product) => (
                  <ProductCard key={product.id} product={product} />
                ))}
              </div>
            ) : (
              <p>No matching in-stock products were found.</p>
            )}
          </>
        )}
      </div>
    </section>
  );
}

export default function App() {
  const [products, setProducts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    const controller = new AbortController();

    async function loadProducts() {
      try {
        const data = await apiRequest("/api/products/", {
          signal: controller.signal,
        });

        if (!Array.isArray(data.products)) {
          throw new Error("The product catalogue could not be displayed.");
        }

        if (!controller.signal.aborted) {
          setProducts(data.products);
        }
      } catch (err) {
        if (!controller.signal.aborted) {
          setError(
            `${err.message} Check that Django is running on port 8002.`
          );
        }
      } finally {
        if (!controller.signal.aborted) {
          setLoading(false);
        }
      }
    }

    loadProducts();

    return () => controller.abort();
  }, []);

  return (
    <main>
      <nav aria-label="Main navigation">
        <a href="/">SmartShop home</a>
        <a href="#search-heading">Search products</a>
        <a href="#assistant-heading">Shopping assistant</a>
        <a href="#recommendations-heading">Customer recommendations</a>
        <a href="/cart/">Your cart</a>
      </nav>

      <header>
        <h1>SmartShop</h1>
        <p>Explore our product catalogue.</p>
      </header>

      <CustomerRecommendations />
      <SmartSearch />
      <ShoppingAssistant />

      <section aria-labelledby="catalogue-heading">
        <h2 id="catalogue-heading">Product catalogue</h2>

        {loading && <p role="status">Loading products…</p>}

        {error && (
          <p className="error" role="alert">{error}</p>
        )}

        {!loading && !error && (
          <>
            <p>{products.length} products available in the catalogue.</p>

            {products.length > 0 ? (
              <div className="product-grid">
                {products.map((product) => (
                  <ProductCard key={product.id} product={product} />
                ))}
              </div>
            ) : (
              <p>No products are available.</p>
            )}
          </>
        )}
      </section>

      <footer>
        <p>
          SmartShop demonstration project. No payment is taken
          and stock is not reserved.
        </p>
      </footer>
    </main>
  );
}