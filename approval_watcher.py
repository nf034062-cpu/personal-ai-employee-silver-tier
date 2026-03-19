import time
import logging
import os
import shutil

# Configuration
INBOX_FOLDER = "Inbox"
PENDING_APPROVAL_FOLDER = "Pending_Approval"
APPROVED_FOLDER = "Approved"
REJECTED_FOLDER = "Rejected"
LOG_FOLDER = "Logs"
LOG_FILE = os.path.join(LOG_FOLDER, "approval_watcher.log")

# Ensure all folders exist
os.makedirs(INBOX_FOLDER, exist_ok=True)
os.makedirs(PENDING_APPROVAL_FOLDER, exist_ok=True)
os.makedirs(APPROVED_FOLDER, exist_ok=True)
os.makedirs(REJECTED_FOLDER, exist_ok=True)
os.makedirs(LOG_FOLDER, exist_ok=True)

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler() # Also print logs to console
    ]
)

def watch_folders():
    logging.info("Approval watcher started. Monitoring folders.")
    while True:
        try:
            # Check for new files in Inbox
            inbox_files = [f for f in os.listdir(INBOX_FOLDER) if os.path.isfile(os.path.join(INBOX_FOLDER, f))]
            for filename in inbox_files:
                logging.info(f"New file detected in Inbox: {filename}")

                # Move the file to pending approval folder
                original_filepath = os.path.join(INBOX_FOLDER, filename)
                pending_filepath = os.path.join(PENDING_APPROVAL_FOLDER, filename)
                shutil.move(original_filepath, pending_filepath)
                logging.info(f"Moved {filename} to Pending Approval folder.")

            # Check for response files in Pending_Approval
            pending_items = os.listdir(PENDING_APPROVAL_FOLDER)
            for item_name in pending_items:
                item_path = os.path.join(PENDING_APPROVAL_FOLDER, item_name)

                if os.path.isfile(item_path) and not item_name.startswith("notify_") and not item_name.startswith("response_"):
                    # This is a file awaiting approval
                    original_filename = item_name
                    original_filepath_in_pending = item_path

                    # Create a notification file for manual review
                    notification_filepath = os.path.join(PENDING_APPROVAL_FOLDER, f"notify_{original_filename}.txt")
                    with open(notification_filepath, "w") as nf:
                        nf.write(f"File found: {original_filename}. Type APPROVE or REJECT in a new file.")
                    logging.info(f"Created notification file: {notification_filepath}")

                elif os.path.isfile(item_path) and item_name.startswith("response_"):
                    # This is a response file
                    response_content = ""
                    with open(item_path, "r") as rf:
                        response_content = rf.read().strip().upper()

                    # Extract original filename from response file name (e.g., response_New Text Document.txt)
                    original_filename = item_name.replace("response_", "").replace(".txt", "")
                    original_filepath_in_pending = os.path.join(PENDING_APPROVAL_FOLDER, original_filename)

                    if "APPROVE" in response_content:
                        destination_folder = APPROVED_FOLDER
                        log_message = f"Approval response found for {original_filename}. Moving to Approved folder."
                        logging.info(log_message)
                    elif "REJECT" in response_content:
                        destination_folder = REJECTED_FOLDER
                        log_message = f"Rejection response found for {original_filename}. Moving to Rejected folder."
                        logging.info(log_message)
                    else:
                        logging.warning(f"Unrecognized response in {item_name}: '{response_content}'. File will not be moved.")
                        # Clean up the response file if the content is not recognized
                        os.remove(item_path)
                        logging.info(f"Removed unrecognized response file: {item_path}")
                        continue # Skip moving if response is unrecognized

                    # Move the file and log the activity
                    if os.path.exists(original_filepath_in_pending):
                        destination_filepath = os.path.join(destination_folder, original_filename)
                        shutil.move(original_filepath_in_pending, destination_filepath)
                        logging.info(f"Moved {original_filename} to {destination_folder}")
                    else:
                        logging.error(f"Original file {original_filename} not found in Pending Approval. Cannot move.")

                    # Clean up the processed response file and the notification file
                    os.remove(item_path)
                    logging.info(f"Removed response file: {item_path}")
                    notification_file_to_remove = os.path.join(PENDING_APPROVAL_FOLDER, f"notify_{original_filename}.txt")
                    if os.path.exists(notification_file_to_remove):
                        os.remove(notification_file_to_remove)
                        logging.info(f"Removed notification file: {notification_file_to_remove}")

            # Wait before checking again
            time.sleep(5) # Check every 5 seconds

        except Exception as e:
            logging.error(f"An error occurred: {e}")
            time.sleep(10) # Wait longer if an error occurs

if __name__ == "__main__":
    watch_folders()
