import json
import threading
import os


class SimpleDB:
    def __init__(self, path):
        self.path = path
        self.lock = threading.Lock()
        if not os.path.exists(self.path):
            with open(self.path, 'w', encoding='utf-8') as f:
                json.dump({}, f)

    def _read(self):
        with self.lock:
            with open(self.path, 'r', encoding='utf-8') as f:
                try:
                    return json.load(f)
                except json.JSONDecodeError:
                    return {}

    def _write(self, data):
        with self.lock:
            with open(self.path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2)

    def get(self, key):
        data = self._read()
        return data.get(key)

    def insert(self, key, value):
        data = self._read()
        data.setdefault(key, [])
        data[key].append(value)
        self._write(data)

    def set(self, key, value):
        data = self._read()
        data[key] = value
        self._write(data)
