import os
import time
import requests
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

WATCH_FOLDER = os.path.expanduser("~/Downloads")
BACKEND_URL = "http://127.0.0.1:8000/api/analyze-local-file"

class NewFileHandler(FileSystemEventHandler):
    def on_created(self, event):
        if event.is_directory:
            return

        filepath = event.src_path

        # wait briefly so file is fully written
        time.sleep(1)

        try:
            with open(filepath, "rb") as f:
                files = {"file": (os.path.basename(filepath), f)}
                response = requests.post(BACKEND_URL, files=files, timeout=30)
                print("Analyzed:", filepath, response.status_code)
        except Exception as e:
            print("Failed:", filepath, e)

if __name__ == "__main__":
    print("Watching folder:", WATCH_FOLDER)
    event_handler = NewFileHandler()
    observer = Observer()
    observer.schedule(event_handler, WATCH_FOLDER, recursive=False)
    observer.start()

    try:
        while True:
            time.sleep(2)
    except KeyboardInterrupt:
        observer.stop()

    observer.join()