
import { useEffect, useState } from "react";
import { useSearchParams } from "react-router-dom";
import { catalogApi } from "../services/api";
import { demoProducts } from "../data/demo";
import ProductCard from "../components/ProductCard";

const PAGE_SIZE = 12;

export default function Shop() {
  const [params] = useSearchParams();

  const [products, setProducts] = useState([]);
  const [categories, setCategories] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const [gender, setGender] = useState(params.get("gender") || "");
  const [season, setSeason] = useState(params.get("season") || "");
  const [category, setCategory] = useState(params.get("category") || "");
  const [sort, setSort] = useState("default");
  const [search, setSearch] = useState(params.get("search") || "");

  const [page, setPage] = useState(1);
  const [totalProducts, setTotalProducts] = useState(0);

  const totalPages = Math.ceil(totalProducts / PAGE_SIZE);

  useEffect(() => {
    catalogApi.categories()
      .then(({ data }) => {
        setCategories(
          Array.isArray(data) ? data : data.categories || []
        );
      })
      .catch((err) => {
        console.error("Failed to load categories:", err);
      });
  }, []);

  // Sync filters with URL
  useEffect(() => {
    setGender(params.get("gender") || "");
    setSeason(params.get("season") || "");
    setCategory(params.get("category") || "");
    setSearch(params.get("search") || "");
    setPage(1);
  }, [params]);

  // Reset page whenever filters or sorting change
  useEffect(() => {
    setPage(1);
  }, [gender, season, category, sort, search]);

  // Fetch products and total count
  useEffect(() => {
    let alive = true;

    const fetchProducts = async () => {
      setLoading(true);
      setError("");

      const query = {
        page,
        sort,
      };

      if (gender) query.gender = gender;
      if (season) query.season = season;
      if (category) query.category = category;
      if (search.trim()) query.search = search.trim();

      try {
        const [productsResponse, countResponse] = await Promise.all([
          catalogApi.products(query),
          catalogApi.productCount(query),
        ]);

        if (!alive) return;

        const data = productsResponse.data;

        const productList = Array.isArray(data)
          ? data
          : data.products || data.items || [];

        setProducts(productList);
        setTotalProducts(Number(countResponse.data) || 0);
      } catch (err) {
        console.error("Failed to load products:", err);

        if (!alive) return;

        // Demo fallback
        const filteredProducts = demoProducts.filter((product) => {
          const matchesGender =
            !gender ||
            product.gender?.toLowerCase() === gender.toLowerCase();

          const matchesSeason =
            !season ||
            product.season?.toLowerCase() === season.toLowerCase();

          const matchesCategory =
            !category ||
            product.category?.category_name?.toLowerCase() ===
              category.toLowerCase() ||
            product.category_name?.toLowerCase() === category.toLowerCase();

          const matchesSearch =
            !search.trim() ||
            product.product_name?.toLowerCase().includes(
              search.trim().toLowerCase()
            );

          return (
            matchesGender &&
            matchesSeason &&
            matchesCategory &&
            matchesSearch
          );
        });

        const start = (page - 1) * PAGE_SIZE;

        setTotalProducts(filteredProducts.length);
        setProducts(filteredProducts.slice(start, start + PAGE_SIZE));

        setError(
          "Showing demo products because the backend could not be reached."
        );
      } finally {
        if (alive) setLoading(false);
      }
    };

    fetchProducts();

    return () => {
      alive = false;
    };
  }, [gender, season, category, sort, search, page]);

  const clearFilters = () => {
    setGender("");
    setSeason("");
    setCategory("");
    setSearch("");
    setSort("default");
    setPage(1);
  };

  return (
    <section className="shop-page">
      <div className="shop-header">
        <div>
          <p className="eyebrow">NIVORA COLLECTION</p>
          <h1>Shop All</h1>
          <p>Find something that fits your style.</p>
        </div>

        <span className="product-count">
          {totalProducts} products
        </span>
      </div>

      <div className="shop-toolbar">
        <div className="shop-filters">
          <select
            value={gender}
            onChange={(e) => setGender(e.target.value)}
          >
            <option value="">All Gender</option>
            <option value="Male">Men</option>
            <option value="Female">Women</option>
          </select>

          <select
            value={category}
            onChange={(e) => setCategory(e.target.value)}
          >
            <option value="">All Categories</option>

            {categories.map((item) => (
              <option
                key={item.category_id}
                value={item.category_name}
              >
                {item.category_name}
              </option>
            ))}
          </select>

          <select
            value={season}
            onChange={(e) => setSeason(e.target.value)}
          >
            <option value="">All Seasons</option>
            <option value="Summer">Summer</option>
            <option value="Winter">Winter</option>
            <option value="All Season">All Season</option>
          </select>
        </div>

        <div className="shop-actions">
          <input
            type="search"
            placeholder="Search products..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />

          <select
            value={sort}
            onChange={(e) => setSort(e.target.value)}
          >
            <option value="default">Recommended</option>
            <option value="name">Name: A to Z</option>
            <option value="price_asc">Price: Low to High</option>
            <option value="price_desc">Price: High to Low</option>
          </select>

          <button type="button" onClick={clearFilters}>
            Clear Filters
          </button>
        </div>
      </div>

      {error && <p className="shop-error">{error}</p>}

      {loading ? (
        <div className="shop-message">Loading products...</div>
      ) : products.length === 0 ? (
        <div className="shop-message">
          <h2>No products found</h2>
          <p>Try changing your filters or search.</p>
          <button type="button" onClick={clearFilters}>
            Clear Filters
          </button>
        </div>
      ) : (
        <>
          <div className="product-grid">
            {products.map((product) => (
              <ProductCard
                key={product.product_id}
                product={product}
              />
            ))}
          </div>

          {totalPages > 1 && (
            <div className="pagination">
              <button
                type="button"
                disabled={page === 1}
                onClick={() => setPage((previous) => previous - 1)}
              >
                ← Previous
              </button>

              {Array.from(
                { length: totalPages },
                (_, index) => index + 1
              ).map((pageNumber) => (
                <button
                  type="button"
                  key={pageNumber}
                  className={
                    page === pageNumber ? "active-page" : ""
                  }
                  onClick={() => setPage(pageNumber)}
                >
                  {pageNumber}
                </button>
              ))}

              <button
                type="button"
                disabled={page === totalPages}
                onClick={() => setPage((previous) => previous + 1)}
              >
                Next →
              </button>
            </div>
          )}
        </>
      )}
    </section>
  );
}
