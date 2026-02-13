
import time
import os
import datetime

# Define the directory to watch
INBOX_DIR = "Inbox"

def create_inbox_file(content: str, source: str) -> str:
    """
    Creates a new markdown file in the /Inbox directory with a timestamp, source, and raw content.
    Returns the path to the created file.
    """
    if not os.path.exists(INBOX_DIR):
        os.makedirs(INBOX_DIR)

    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    # Use a simple hash of content to ensure unique filenames if multiple inputs arrive simultaneously
    # This is a simplification; in a real system, you might use a UUID or more robust method.
    content_hash = hex(hash(content))[-8:]
    filename = f"input_{timestamp}_{content_hash}.md"
    file_path = os.path.join(INBOX_DIR, filename)

    # Prepare the content for the markdown file
    markdown_content = f"""
# New Input

**Timestamp:** {datetime.datetime.now().isoformat()}
**Source:** {source}

---

## Raw Content

```
{content}
```
"""

    with open(file_path, "w") as f:
        f.write(markdown_content)
    print(f"Created new input file: {file_path}")
    return file_path

# This part of the script is for demonstration and would typically be integrated
# with a file system monitoring library (e.g., watchdog) in a real application.
# For this Bronze Tier, the user will manually call `create_inbox_file`.

if __name__ == "__main__":
    print(f"Watcher script ready. Use create_inbox_file() to simulate new inputs.")
    print(f"Example: create_inbox_file('This is a test email content.', 'test@example.com')")

