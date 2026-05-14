# SFXFlow - Project Technical Summary & Architecture Plan

## 0. STRICT AI DIRECTIVE (READ FIRST)
Do NOT change or deviate from any technologies, models, or architectural structures defined in this document. You must strictly follow these specifications. If a modification is absolutely necessary due to technical constraints or best practices, you MUST stop, explain the issue, and explicitly ASK THE USER for permission before making any changes.

## 1. Project Summary & Core Features
SFXFlow is a web-based audio revision platform for sound designers.
* **Core Feature 1 (Kanban):** Uploaded SFX files are stored in hierarchical folders and managed via a drag-and-drop Kanban board across 3 columns: "To Do", "Revision", and "Done".
* **Core Feature 2 (Audio Ducking & Voice Comments):** During audio playback, the main track volume automatically ducks (lowers) at specific timestamps, allowing users to record and attach voice comments (feedback) via microphone.

## 2. Technology Stack
* **Backend Framework:** Python, Django
* **Database:** SQLite (for development)
* **Frontend:** HTML5, Tailwind CSS, Vanilla JavaScript
* **Critical APIs (JavaScript):**
    * `Web Audio API`: For Audio Ducking operations.
    * `MediaRecorder API`: For capturing microphone voice notes.
    * `HTML5 Drag and Drop API`: For moving cards on the Kanban board.

## 3. Database Models (Draft)
1.  **Users:** Roles for Visitor, Member, and Admin.
2.  **Folders:** Hierarchical audio grouping (e.g., Ambience > Forest).
3.  **Audio Files:** The uploaded SFX files and their current Kanban status.
4.  **Voice Comments:** Linked to Audio_File_ID, Start Second, End Second, and the recorded Audio Blob.

## 4. Templates & UI Structure
* `base.html`: Main layout wrapper, dynamic top navbar, and footer.
* `index.html`: Landing page (Already created).
* `login.html` & `register.html`: User authentication forms.
* `contact.html`: Contact form layout.
* `dashboard.html`: Left sidebar for the folder tree, right area for the 3-column Kanban board.
* `player.html`: Large audio player UI, timestamped comment list, and new voice comment recording panel.

## 5. Django Directory Architecture
```text
sfxflow_project/
├── sfxflow_core/      # Core settings (settings.py, urls.py)
├── accounts/          # Auth and User management app
├── library/           # Folders, File uploads, and Kanban app
├── feedback/          # Voice Comments and Audio Ducking app
├── templates/         # Shared HTML templates
├── static/            # Tailwind CSS, custom JS (kanban.js, ducking.js)
└── media/             # Uploaded SFX files and voice notes
```
