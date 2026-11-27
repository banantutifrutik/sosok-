import { useEffect, useState } from "react";
import { WS } from "../api";

/**

 */
export default function ConnectionBadge() {
  const [status, setStatus] = useState("idle");

  useEffect(() => {
    const username = localStorage.getItem("username");
    if (!username) return;
    const ws = new WebSocket(`${WS}/${encodeURIComponent(username)}`);
    setStatus("connecting");
    ws.onopen = () => setStatus("online");
    ws.onclose = () => setStatus("offline");
    ws.onerror = () => setStatus("error");
    return () => ws.close();
  }, []);

  return <span className={`badge ${status}`}>{status}</span>;
}ы