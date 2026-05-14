# Frontend Generation: Controlled Sequential Workflow

## Step 0: STRICT CONTEXT RULES (READ ONCE)
1. Read `DESIGN.md` and `index.html` **ONLY ONCE** to memorize the visual DNA (color palette, visual rules, button shapes).
2. For all generated files, ALL visible UI text MUST be in Turkish.
3. Keep this context in memory. Do not re-read these files during the execution of steps below unless explicitly instructed.

## Step 1: Sequential Execution Triggers
Generate the HTML files mentioned below in a controlled, sequential manner. Do not proceed to the next step until explicitly instructed by the user.

### STEP 1.1: Authentication (Login/Register) Pages
* **Files to Generate:** `login.html` and `register.html`.
* **Rules:**
    * Include Header & Footer from `index.html`.
    * Use centered premium dark-mode card layouts.
    * **CRITICAL:** You must use the EXACT animated logo div and 'SFXFLOW' text from `index.html` and place it at the top of these authentication forms.
    * Add specific fields for each form as planned.
* **Status:** WAITING for user trigger.

### STEP 1.2: Contact Page
* **File to Generate:** `contact.html`.
* **Rules:**
    * 2-column layout (Contact info on left, Form on right).
    * Include Header & Footer.
    * Maintain design consistency.
* **Status:** WAITING for user trigger.

### STEP 1.3: Integrated Library/Dashboard (Core Feature)
* **File to Generate:** `dashboard.html`.
* **Rules:**
    * Left Sidebar (25%): Folder tree.
    * Main Area (75%): 3-column Kanban board ('İncelenecek', 'Revize Bekliyor', 'Tamamlandı').
    * **CRITICAL DESIGN UPDATE:** Inside Kanban columns, use the list view design from `image_6.png`. Each audio card must feature: Pack icon, Filename, **Simple gray waveform** (no large interactive waveform, as per user instruction), and Duration.
    * **CRITICAL INTERACTION:** Add UI placeholders (e.g., icons) on the audio cards for 'Yeni Metin Yorum Ekle' and 'Yeni Sesli Not Kaydet'.
    * Show timestamped comments (e.g., '00:12 - Patlama sesi çok tiz') within the card details, linked to the seconds representation.
* **Status:** WAITING for user trigger.
