import { useEffect, useState } from "react";

export default function NotificationToast({ wsRef, username }) {
  const [items, setItems] = useState([]);

  useEffect(() => {
    if (!wsRef?.current) return;
    const ws = wsRef.current;
    const handler = (e) => {
      try {
        const data = JSON.parse(e.data);
        if (data.type === "targeted" || data.type === "system") {
          const id = Date.now() + Math.random();
          setItems(prev => [...prev, { id, text: data.text, type: data.type }]);
          setTimeout(() => {
            setItems(prev => prev.filter(x => x.id !== id));
          }, 4000);
        }
      } catch {}
    };
    ws.addEventListener("message", handler);
    return () => ws.removeEventListener("message", handler);
  }, [wsRef]);

  if (!items.length) return null;

  return (
    <div className="toasts">
      {items.map(it => (
        <div key={it.id} className={`toast ${it.type}`}>{it.text}</div>
      ))}
    </div>
  );
}