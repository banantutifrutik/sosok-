import { useState } from "react";
import { Routes, Route, Navigate } from "react-router-dom";
import Layout from "./components/Layout.jsx";
import BoardPage from "./pages/BoardPage.jsx";
import TaskPage from "./pages/TaskPage.jsx";
import ProfilePage from "./pages/ProfilePage.jsx";

export default function App() {
  // Имя пользователя храним в состоянии + localStorage
  const [username, setUsername] = useState(
    () => localStorage.getItem("username") || ""
  );

  const login = (name) => {
    localStorage.setItem("username", name);
    setUsername(name);
  };

  const logout = () => {
    localStorage.removeItem("username");
    setUsername("");
  };

  if (!username) {
    return <LoginScreen onLogin={login} />;
  }

  return (
    <Layout username={username} onLogout={logout}>
      <Routes>
        <Route path="/" element={<BoardPage username={username} />} />
        <Route path="/task/:id" element={<TaskPage username={username} />} />
        <Route path="/profile" element={<ProfilePage username={username} />} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </Layout>
  );
}

function LoginScreen({ onLogin }) {
  const [name, setName] = useState("");
  return (
    <div className="login-screen">
      <form
        className="card"
        onSubmit={(e) => {
          e.preventDefault();
          if (name.trim()) onLogin(name.trim());
        }}
      >
        <h1>Task Board</h1>
        <p className="muted">Введите имя, чтобы войти</p>
        <input
          type="text"
          value={name}
          onChange={(e) => setName(e.target.value)}
          placeholder="Ваше имя"
          autoFocus
        />
        <button type="submit">Войти</button>
      </form>
    </div>
  );
}