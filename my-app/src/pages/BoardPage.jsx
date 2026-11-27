import { useEffect, useRef, useState } from "react";
import { Link } from "react-router-dom";
import { getTasks, createTask, updateTask, deleteTask, WS } from "../api";
import NotificationToast from "../components/NotificationToast.jsx";

const COLUMNS = [
  { key: "todo", title: "Todo" },
  { key: "doing", title: "Doing" },
  { key: "done", title: "Done" },
];

export default function BoardPage({ username }) {
  const [tasks, setTasks] = useState([]);
  const [newTitle, setNewTitle] = useState("");
  const [error, setError] = useState(null);
  const [progress, setProgress] = useState(0);
  const wsRef = useRef(null);

  // ---------- Загрузка задач ----------
  const reload = async () => {
    try {
      setTasks(await getTasks());
    } catch (e) {
      setError("Не удалось загрузить задачи");
    }
  };

  useEffect(() => { reload(); }, []);

  // ---------- WebSocket: live-обновления ----------
  useEffect(() => {
    const ws = new WebSocket(`${WS}/${encodeURIComponent(username)}`);
    wsRef.current = ws;

    ws.onmessage = (e) => {
      try {
        const data = JSON.parse(e.data);
        if (data.type === "task") reload();
        if (data.type === "error") setError(data.text);
      } catch {}
    };

    ws.onerror = () => setError("WebSocket-соединение потеряно");
    return () => ws.close();
  }, [username]);

  // ---------- SSE: прогресс при добавлении задач ----------
  const runProgress = () => {
    setProgress(0);
    const es = new EventSource("http://localhost:8000/api/progress");
    es.addEventListener("progress", (e) => {
      const d = JSON.parse(e.data);
      setProgress(d.value);
    });
    es.addEventListener("complete", () => {
      setProgress(100);
      es.close();
    });
    es.onerror = () => es.close();
  };

  const addTask = async (e) => {
    e.preventDefault();
    const title = newTitle.trim();
    if (!title) return;
    try {
      await createTask({ title, assignee: username });
      setNewTitle("");
      runProgress();
    } catch (e) {
      setError(e.response?.data?.detail || "Ошибка создания задачи");
    }
  };

  const move = async (id, status) => {
    try {
      await updateTask(id, { status });
    } catch (e) {
      setError("Ошибка обновления задачи");
    }
  };

  const remove = async (id) => {
    try {
      await deleteTask(id);
    } catch (e) {
      setError("Ошибка удаления");
    }
  };

  // ---------- UI ----------
  return (
    <div>
      <h2>Доска задач</h2>

      <form className="card add-form" onSubmit={addTask}>
        <input
          type="text"
          value={newTitle}
          onChange={(e) => setNewTitle(e.target.value)}
          placeholder="Новая задача..."
        />
        <button type="submit">Добавить</button>
      </form>

      {progress > 0 && progress < 100 && (
        <div className="progress-wrap small">
          <div className="progress-bar" style={{ width: `${progress}%` }} />
          <span className="progress-text">{progress}%</span>
        </div>
      )}

      <div className="board">
        {COLUMNS.map(col => (
          <div key={col.key} className="column">
            <h3>{col.title}</h3>
            {tasks.filter(t => t.status === col.key).map(t => (
              <div key={t.id} className="task">
                <Link to={`/task/${t.id}`} className="task-title">{t.title}</Link>
                <div className="task-meta">
                  {t.assignee && <span className="assignee">@{t.assignee}</span>}
                </div>
                <div className="task-actions">
                  {col.key !== "doing" && (
                    <button className="mini" onClick={() => move(t.id, "doing")}>
                      → Doing
                    </button>
                  )}
                  {col.key !== "done" && (
                    <button className="mini" onClick={() => move(t.id, "done")}>
                      → Done
                    </button>
                  )}
                  <button className="mini danger" onClick={() => remove(t.id)}>✕</button>
                </div>
              </div>
            ))}
          </div>
        ))}
      </div>

      {error && <div className="card error">{error}</div>}
      <NotificationToast wsRef={wsRef} username={username} />
    </div>
  );
}