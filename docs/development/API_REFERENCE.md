# Smart Surveillance System Pro — API Reference

- **Health**: `GET /health`
- **Auth**: `POST /auth/login`, `POST /auth/register`, `GET /auth/me`
- **Cameras**: `GET /cameras`, `POST /cameras`, `DELETE /cameras/{id}`
- **Detection**: `POST /detect/image`, `POST /detect/video`, `GET /stream/{camera_id}`
- **Incidents & Alerts**: `GET /incidents`, `PATCH /incidents/{id}`, `GET /alerts`, `GET /notifications`
- **Reports**: `GET /reports`, `GET /reports/download/{filename}`
