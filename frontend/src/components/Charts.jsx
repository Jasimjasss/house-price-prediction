export function BarChart({title, items, label, value}) {
  const max = Math.max(...items.map((item) => item[value]), 1);
  return <div className="card"><h3>{title}</h3>{items.map((item) => (
    <div className="bar-row" key={item[label]}>
      <span>{item[label]}</span>
      <div className="bar-track"><div className="bar" style={{width: `${(item[value] / max) * 100}%`}} /></div>
      <b>₹{item[value]} L</b>
    </div>))}</div>;
}
