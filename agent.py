import os
import shutil
import datetime
import re

INBOX_DIR = "Inbox"
NEEDS_ACTION_DIR = "Needs_Action"
DONE_DIR = "Done"
DASHBOARD_FILE = "Dashboard.md"

def classify_file(content: str) -> str:
    """
    Classifies the file content based on predefined rules.
    Returns the target directory name.
    """
    content_upper = content.upper()
    
    # Check for negative urgent indicators first to override positive ones if present
    if "NO URGENT" in content_upper or "NOT URGENT" in content_upper:
        return DONE_DIR

    # Then check for positive urgent indicators with word boundaries for precision
    if re.search(r'\bURGENT\b', content_upper) or \
       re.search(r'\bASAP\b', content_upper) or \
       "PLEASE REVIEW" in content_upper:
        return NEEDS_ACTION_DIR
    
    return DONE_DIR

def _initialize_dashboard():
    """
    Initializes the Dashboard.md file with a default structure if it doesn't exist.
    """
    if not os.path.exists(DASHBOARD_FILE):
        default_content = """# Dashboard

## New Inputs
No new inputs at this time.

## Needs Action
None.

## Completed
None.

## Notes for Human
-
"""
        with open(DASHBOARD_FILE, 'w') as f:
            f.write(default_content)
        print(f"Initialized {DASHBOARD_FILE}")

def update_dashboard(needs_action_files: dict, done_files: dict, processing_notes: list):
    """
    Updates the Dashboard.md file with the current status of files moved
    to Needs_Action and Done, and general processing notes.
    """
    _initialize_dashboard() # Ensure dashboard exists

    with open(DASHBOARD_FILE, 'r') as f:
        dashboard_content = f.read()

    # Update Needs Action section
    needs_action_list = "\n".join([f"- {filename} (from {source_dir})" for filename, source_dir in needs_action_files.items()])
    if not needs_action_list:
        needs_action_list = "None."
    dashboard_content = re.sub(r'(## Needs Action\n)(.*?)(?=\n##|$)', r'\1' + needs_action_list + r'\n', dashboard_content, flags=re.DOTALL)

    # Update Completed section
    done_list = "\n".join([f"- {filename} (from {source_dir})" for filename, source_dir in done_files.items()])
    if not done_list:
        done_list = "None."
    dashboard_content = re.sub(r'(## Completed\n)(.*?)(?=\n##|$)', r'\1' + done_list + r'\n', dashboard_content, flags=re.DOTALL)

    # Update Notes for Human section
    notes_list = "\n".join([f"- {note}" for note in processing_notes])
    if not notes_list:
        notes_list = "-"
    dashboard_content = re.sub(r'(## Notes for Human\n)(.*?)(?=\n##|$)', r'\1' + notes_list + r'\n', dashboard_content, flags=re.DOTALL)

    # Clear New Inputs section - as all inbox files are processed
    dashboard_content = re.sub(r'(## New Inputs\n)(.*?)(?=\n##|$)', r'\1No new inputs at this time.\n', dashboard_content, flags=re.DOTALL)

    with open(DASHBOARD_FILE, 'w') as f:
        f.write(dashboard_content)
    print(f"Updated {DASHBOARD_FILE}")

def process_inbox():
    """
    Scans the inbox folder, processes each unprocessed file, classifies it,
    moves it to the correct folder, and updates the dashboard.
    """
    print(f"Agent triggered: Processing {INBOX_DIR}...")
    
    _initialize_dashboard() # Ensure dashboard exists and is properly structured

    needs_action_files = {}
    done_files = {}
    processing_notes = []

    if not os.path.exists(INBOX_DIR):
        print(f"{INBOX_DIR} does not exist. Creating it.")
        os.makedirs(INBOX_DIR)
        processing_notes.append(f"{datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')} - Agent started, Inbox did not exist, created it.")
        update_dashboard(needs_action_files, done_files, processing_notes)
        return

    # Create target directories if they don't exist
    os.makedirs(NEEDS_ACTION_DIR, exist_ok=True)
    os.makedirs(DONE_DIR, exist_ok=True)

    files_in_inbox = [f for f in os.listdir(INBOX_DIR) if os.path.isfile(os.path.join(INBOX_DIR, f))]

    if not files_in_inbox:
        print(f"No new files in {INBOX_DIR}.")
        processing_notes.append(f"{datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')} - No new files in Inbox.")
        update_dashboard(needs_action_files, done_files, processing_notes)
        return

    for filename in files_in_inbox:
        file_path = os.path.join(INBOX_DIR, filename)
        
        # Retry mechanism for file processing
        max_retries = 1
        for attempt in range(max_retries + 1):
            try:
                with open(file_path, 'r') as f:
                    content = f.read()

                target_dir = classify_file(content)
                destination_path = os.path.join(target_dir, filename)

                shutil.move(file_path, destination_path)
                note = f"Processed '{filename}'. Moved to '{target_dir}'."
                processing_notes.append(f"{datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')} - {note}")
                
                if target_dir == NEEDS_ACTION_DIR:
                    needs_action_files[filename] = INBOX_DIR
                else:
                    done_files[filename] = INBOX_DIR
                
                print(note)
                break # Break from retry loop if successful
            except Exception as e:
                error_message = f"Error processing '{filename}' (Attempt {attempt + 1}/{max_retries + 1}): {e}"
                print(error_message)
                if attempt == max_retries:
                    failed_note = f"Failed to process '{filename}' after {max_retries + 1} attempts. Error: {e}"
                    processing_notes.append(f"{datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')} - {failed_note}")
                    # For now, if all retries fail, the file remains in the inbox and a note is added.
                    # A more advanced system might move it to an 'error' directory.
    
    update_dashboard(needs_action_files, done_files, processing_notes)
    
    print(f"Agent finished processing {INBOX_DIR}.")

if __name__ == "__main__":
    process_inbox()
