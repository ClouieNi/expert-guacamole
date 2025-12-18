from datetime import datetime


def debug_log(source, message):
    print(f"[{datetime.now().strftime('%H:%M:%S')}] [{source}] {message}")

