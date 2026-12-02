import { StrictMode } from "react";
import { createRoot } from "react-dom/client";

import App from "./App.jsx";
import Cart from "./Cart.jsx";
import Checkout from "./Checkout.jsx";
import ProductDetails from "./ProductDetails.jsx";

import "./index.css";
import "./App.css";

const pathname = window.location.pathname;

const productMatch = pathname.match(
  /^\/products\/([^/]+)\/?$/
);

let page;

if (productMatch) {
  page = (
    <ProductDetails
      productId={decodeURIComponent(productMatch[1])}
    />
  );
} else if (/^\/cart\/?$/.test(pathname)) {
  page = <Cart />;
} else if (/^\/checkout\/?$/.test(pathname)) {
  page = <Checkout />;
} else {
  page = <App />;
}

createRoot(document.getElementById("root")).render(
  <StrictMode>
    {page}
  </StrictMode>
);