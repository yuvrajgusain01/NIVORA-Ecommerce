import { Link } from "react-router-dom";
import { ArrowUpRight } from "lucide-react";
import { useEffect, useState } from "react";
import { catalogApi } from "../services/api";
import { demoProducts } from "../data/demo";
import ProductCard from "../components/ProductCard";
import SectionHeading from "../components/SectionHeading";

export default function Home() {
  const [products,setProducts] = useState(demoProducts);
  useEffect(()=>{catalogApi.products({limit:8,page:1}).then(({data})=>setProducts(Array.isArray(data)?data:data.items||data.products||[])).catch(()=>{});},[]);
  return <>
    <section className="hero"><div className="hero-copy"><span className="eyebrow light">THE NEW EVERYDAY</span><h1>Style that<br/><em>stays with you.</em></h1><p>Thoughtful pieces. Effortless combinations. A wardrobe that feels like you.</p><Link className="btn btn-light" to="/shop">Explore the collection <ArrowUpRight size={17}/></Link></div><div className="hero-art"><div className="hero-orbit"></div><div className="hero-stamp">N / 01<br/>NEW SEASON</div><span className="hero-caption">A little less ordinary.</span></div></section>
    <section className="category-strip"><Link to="/shop?gender=Male"><span>01 / FOR HIM</span><strong>Everyday<br/>uniforms</strong><i>Explore ↗</i></Link><Link to="/shop?gender=Female"><span>02 / FOR HER</span><strong>Modern<br/>expressions</strong><i>Explore ↗</i></Link><Link to="/shop?category=Accessories"><span>03 / THE DETAILS</span><strong>Finishing<br/>touches</strong><i>Explore ↗</i></Link></section>
    <section className="section container"><SectionHeading eyebrow="CURATED FOR YOU" title="The considered edit" link={<Link className="text-link" to="/shop">View all pieces ↗</Link>}/><div className="product-grid">{products.slice(0,8).map((p)=><ProductCard key={p.product_id||p.id} product={p}/>)}</div></section>
    <section className="manifesto"><span className="eyebrow">OUR POINT OF VIEW</span><h2>Good style isn't loud.<br/><em>It's unmistakably yours.</em></h2><Link to="/shop" className="text-link">Find your next favourite ↗</Link></section>
  </>;
}
