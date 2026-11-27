import { NavLink } from "react-router-dom";
import ConnectionBadge from "./ConnectionBadge.jsx";

export default function Layout({ username, onLogout, children }) {
  return (
    <div className="app">
      <header className="topbar">
        <div className="brand">📋 Task Board</div>
        <nav>
          <NavLink to="/" end>Доска</NavLink>
          <NavLink to="/profile">Профиль</NavLink>
        </nav>
        <div className="topbar-right">
          <ConnectionBadge />
          <span className="user">{username}</span>
          <button className="secondary" onClick={onLogout}>Выйти</button>
        </div>
      </header>
      <main className="content">{children}</main>
    </div>
  );
}