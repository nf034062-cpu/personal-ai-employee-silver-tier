import os
import time
import shutil

# --- Configuration ---
INBOX_DIR = "Inbox"
PENDING_APPROVAL_DIR = "Pending_Approval"
APPROVED_DIR = "Approved"
REJECTED_DIR = "Rejected"

# --- Directory Setup ---

def setup_directories():
    """Ensures all necessary directories exist."""
    directories = [INBOX_DIR, PENDING_APPROVAL_DIR, APPROVED_DIR, REJECTED_DIR]
    for directory in directories:
        if not os.path.exists(directory):
            try:
                os.makedirs(directory)
                print(f"Created directory: {directory}")
            except OSError as e:
                print(f"Error creating directory {directory}: {e}")
                exit(1)

# --- File Processing Functions ---

def process_inbox():
    """Moves files from Inbox to Pending_Approval."""
    if not os.path.exists(INBOX_DIR):
        return

    for filename in os.listdir(INBOX_DIR):
        source_path = os.path.join(INBOX_DIR, filename)
        if os.path.isfile(source_path):
            pending_path = os.path.join(PENDING_APPROVAL_DIR, filename)
            try:
                shutil.move(source_path, pending_path)
                print(f"Moved '{filename}' to '{PENDING_APPROVAL_DIR}'")
            except Exception as e:
                print(f"Error moving '{filename}' from Inbox: {e}")

def process_approval_triggers():
    """Checks for APPROVE or REJECT trigger files and processes Pending_Approval folder."""
    if not os.path.exists(PENDING_APPROVAL_DIR):
        return

    trigger_files = os.listdir(PENDING_APPROVAL_DIR)
    approve_trigger_found = False
    reject_trigger_found = False

    for filename in trigger_files:
        if filename == "APPROVE":
            approve_trigger_found = True
            break
        elif filename == "REJECT":
            reject_trigger_found = True
            break

    if approve_trigger_found:
        print("Detected APPROVE trigger. Moving all files to Approved folder.")
        destination_folder = APPROVED_DIR
        trigger_file_name = "APPROVE"
    elif reject_trigger_found:
        print("Detected REJECT trigger. Moving all files to Rejected folder.")
        destination_folder = REJECTED_DIR
        trigger_file_name = "REJECT"
    else:
        # No trigger file found, return early
        return

    # Process all files in Pending_Approval, except the trigger file itself
    files_to_process = [f for f in os.listdir(PENDING_APPROVAL_DIR) if f != trigger_file_name]

    if not files_to_process:
        print("No files found in Pending_Approval to process.")
        # Clean up the trigger file if no other files were processed
        try:
            trigger_path = os.path.join(PENDING_APPROVAL_DIR, trigger_file_name)
            os.remove(trigger_path)
            print(f"Removed trigger file: {trigger_file_name}")
        except Exception as e:
            print(f"Error removing trigger file {trigger_file_name}: {e}")
        return

    for filename in files_to_process:
        source_path = os.path.join(PENDING_APPROVAL_DIR, filename)
        if os.path.isfile(source_path):
            destination_path = os.path.join(destination_folder, filename)
            try:
                shutil.move(source_path, destination_path)
                print(f"Moved '{filename}' to '{destination_folder}' ({trigger_file_name})")
            except Exception as e:
                print(f"Error moving '{filename}' to '{destination_folder}': {e}")

    # After processing all files, remove the trigger file
    try:
        trigger_path = os.path.join(PENDING_APPROVAL_DIR, trigger_file_name)
        os.remove(trigger_path)
        print(f"Removed trigger file: {trigger_file_name}")
    except Exception as e:
        print(f"Error removing trigger file {trigger_file_name}: {e}")

# --- Main Execution Loop ---

if __name__ == "__main__":
    print("Starting the approval system watcher...")
    setup_directories()

    # Initial check to process any files that might already be in Inbox
    process_inbox()

    print("Monitoring directories for changes. Press Ctrl+C to stop.")
    try:
        while True:
            # Check for new files in Inbox
            process_inbox()

            # Check for approval/rejection triggers in Pending_Approval
            process_approval_triggers()

            # Wait for a short interval before checking again
            time.sleep(5)  # Check every 5 seconds

    except KeyboardInterrupt:
        print("\nStopping the approval system watcher.")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
