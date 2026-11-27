import axios from "axios";

export const API = "http://localhost:8000";
export const WS = "ws://localhost:8000/ws";
export const SSE = "http://localhost:8000/api/progress";

export const http = axios.create({ baseURL: API });

export const getTasks = () => http.get("/api/tasks").then(r => r.data);
export const getTask = (id) => http.get(`/api/tasks/${id}`).then(r => r.data);
export const createTask = (payload) => http.post("/api/tasks", payload).then(r => r.data);
export const updateTask = (id, payload) => http.patch(`/api/tasks/${id}`, payload).then(r => r.data);
export const deleteTask = (id) => http.delete(`/api/tasks/${id}`);
export const getUsers = () => http.get("/api/users").then(r => r.data);
export const uploadAvatar = (username, file, onProgress) => {
  const fd = new FormData();
  fd.append("file", file);
  return http.post(`/api/upload/avatar/${username}`, fd, {
    headers: { "Content-Type": "multipart/form-data" },
    onUploadProgress: onProgress,
  }).then(r => r.data);
};