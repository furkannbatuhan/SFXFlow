# 🚀 SFXFlow Backend Architecture and Implementation Plan

This file defines the server-side (backend) development process and database architecture for the SFXFlow project. The project will be built using the Django framework and SQLite database in a modular structure.

## 📂 1. Architectural Structure (Reference: image_9cf5a2.png)
The project consists of 3 main apps, each with its own area of responsibility:
- **accounts**: User registration, login, and session management.
- **library**: Folder hierarchy, audio file management, and Kanban logic.
- **feedback**: Timestamped text/audio comments on audio files.

## 🗄️ 2. Database Models and Technical Details
Database relationships are designed according to professional Asset Management system standards.

### Folder Model
- **Hierarchy:** Self-referential structure using a `parent` ForeignKey.
- **Navigation:** Folder path tracking to support Breadcrumbs.
- **Ownership:** Each folder is tied to a specific user (`owner`).

### AudioFile Model
- **Validation:** Restricted to `.wav` and `.mp3` extensions only (using `FileExtensionValidator`).
- **Kanban State:** Tracked via the `status` field (e.g., To Review, Needs Revision, Completed).
- **Bulk Upload:** Support for uploading multiple audio files simultaneously.

## 🗺️ 3. Development Roadmap

- [ ] **Phase 1: Setup and Core Structure**
  - Initialize the Django project and create the apps (`accounts`, `library`, `feedback`).
  - Configure SQLite, Media (audio files), and Static (design files) settings in `settings.py`.

- [ ] **Phase 2: Database Architecture Construction**
  - Implement `Folder` and `AudioFile` models.
  - Create database tables (`makemigrations` & `migrate`).
  - Configure the Django Admin panel.

- [ ] **Phase 3: Authentication System**
  - Connect the prepared `login.html` and `register.html` templates to backend views.
  - Ensure user-specific data isolation.

- [ ] **Phase 4: Dynamic Dashboard Integration**
  - Make `dashboard.html` dynamic.
  - Implement database updates for drag-and-drop actions.
  - Code the logic for breadcrumbs and in-folder navigation.

---
*Note: This plan will be updated as needed during the development process.*
