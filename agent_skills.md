# AGENT SKILLS

This document defines the core capabilities (skills) of the Bronze_FTE agent. Each skill is designed to be modular and can be upgraded or replaced independently.

---

## 1. Read_Input

-   **Purpose:** To read the content of a newly detected input file from the `/Inbox` folder.
-   **Input:** `file_path` (string) - The absolute path to the input file.
-   **Output:** `content` (string) - The entire textual content of the input file.
-   **Failure Behavior:**
    -   If `file_path` does not exist, return an empty string and log a "File not found" error to a temporary log (to be reflected in the dashboard if part of a main workflow failure).
    -   If there are permission issues, return an empty string and log a "Permission denied" error.

---

## 2. Classify_Input

-   **Purpose:** To categorize the raw content of an input based on predefined rules (e.g., from `Company_Handbook.md`). For Bronze Tier, this will be a simple keyword-based classification.
-   **Input:** `content` (string) - The raw content of the input file.
-   **Output:** `category` (string) - A classification label (e.g., "Urgent", "Informational", "Action Required", "Unknown").
-   **Failure Behavior:**
    -   If `content` is empty, return "Unknown" as the category.
    -   If no classification rules are met, default to "Unknown".

---

## 3. Move_File

-   **Purpose:** To move a file from its current location (e.g., `/Inbox`) to a designated target folder (e.g., `/Needs_Action`, `/Done`).
-   **Input:**
    -   `source_path` (string) - The absolute path of the file to be moved.
    -   `destination_folder` (string) - The absolute path of the target folder.
-   **Output:** `new_path` (string) - The absolute path of the file in its new location.
-   **Failure Behavior:**
    -   If `source_path` does not exist, log a "Source file not found" error.
    -   If `destination_folder` does not exist, attempt to create it; if creation fails due to permissions, log a "Destination folder error".
    -   If file move fails (e.g., permission issues, disk full), log a "File move failed" error.
    -   In case of any failure, return `None`.

---

## 4. Update_Dashboard

-   **Purpose:** To update the `Dashboard.md` file with new input information, categorized status, and any necessary human actions.
-   **Input:**
    -   `dashboard_path` (string) - The absolute path to the `Dashboard.md` file.
    -   `new_input_entry` (string) - A markdown-formatted string representing the new input for the "New Inputs" section.
    -   `needs_action_entry` (string, optional) - A markdown-formatted string for the "Needs Action" section.
    -   `completed_entry` (string, optional) - A markdown-formatted string for the "Completed" section.
    -   `error_note` (string, optional) - A markdown-formatted string for the "Notes for Human" section, specifically for errors.
-   **Output:** `success` (boolean) - `True` if the dashboard was updated, `False` otherwise.
-   **Failure Behavior:**
    -   If `dashboard_path` does not exist, log a "Dashboard file not found" error.
    -   If there are permission issues during write, log a "Dashboard write failed" error.
    -   In case of any failure, return `False`.
    -   The agent should attempt to retry writing to the dashboard once if a failure occurs.

---
