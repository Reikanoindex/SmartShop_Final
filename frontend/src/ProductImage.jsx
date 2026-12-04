import productIllustrations from "./assets/product-illustrations.png";

// Each cell of the illustration sheet matches a seeded catalogue product.
const productCells = {
  P001: [0, 0],
  P002: [1, 0],
  P003: [2, 0],
  P004: [0, 1],
  P005: [1, 1],
  P006: [2, 1],
  P007: [0, 2],
  P008: [1, 2],
  P009: [2, 2],
};

export default function ProductImage({ product }) {
  const cell = productCells[product.id];

  if (!cell) {
    return null;
  }

  const [column, row] = cell;

  return (
    <figure className="product-image">
      <svg
        viewBox={`${column * 100} ${row * 100} 100 100`}
        role="img"
        aria-label={`Illustration of ${product.name}`}
        focusable="false"
      >
        <image href={productIllustrations} width="300" height="300" />
      </svg>
      <figcaption>Demo illustration</figcaption>
    </figure>
  );
}
