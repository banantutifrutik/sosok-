  if (error) return <div className="card error">{error}</div>;
  if (!task) return <div className="card muted">Загрузка...</div>;

  return (
    <div>
      <div className="header">
        <h2>Задача</h2>
        <Link to="/" className="secondary button-link">← Назад к доске</Link>
      </div>

      <div className="card">
        {editing ? (
          <div className="edit-form">
            <label>
              Название
              <input
                type="text"
                value={form.title}
                onChange={(e) => setForm({ ...form, title: e.target.value })}
              />
            </label>
            <label>
              Описание
              <textarea
                rows={4}
                value={form.description}
                onChange={(e) => setForm({ ...form, description: e.target.value })}
              />
            </label>
            <label>
              Статус
              <select
                value={form.status}
                onChange={(e) => setForm({ ...form, status: e.target.value })}
              >
                <option value="todo">Todo</option>
                <option value="doing">Doing</option>
                <option value="done">Done</option>
              </select>
            </label>
            <div className="actions">
              <button onClick={save}>Сохранить</button>
              <button className="secondary" onClick={() => setEditing(false)}>
                Отмена
              </button>
            </div>
          </div>
        ) : (
          <div className="view-form">
            <h3>{task.title}</h3>
            <p className="muted">{task.description || "Без описания"}</p>
            <p>
              Статус: <strong>{task.status}</strong>
              {task.assignee && <> | Исполнитель: <strong>@{task.assignee}</strong></>}
            </p>
            <p className="meta">
              Создана: {new Date(task.created_at).toLocaleString()}<br />
              Обновлена: {new Date(task.updated_at).toLocaleString()}
            </p>
            <div className="actions">
              <button onClick={() => setEditing(true)}>Редактировать</button>
              <button className="secondary danger" onClick={remove}>Удалить</button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
