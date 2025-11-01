import os, sys, threading, webbrowser
from app import create_app

def resource_path(relative_path):
    if getattr(sys, 'frozen', False):
        base = sys._MEIPASS
    else:
        base = os.path.abspath(".")
    return os.path.join(base, relative_path)

base = os.path.dirname(resource_path(''))
instance_path = os.path.join(base, 'instance')
os.makedirs(instance_path, exist_ok=True)

app = create_app(instance_path=instance_path)

def open_browser(port):
    webbrowser.open(f'http://127.0.0.1:{port}')

if __name__ == "__main__":
    port = 5000
    threading.Timer(1.0, lambda: open_browser(port)).start()
    app.run(host='127.0.0.1', port=port, threaded=True)
