"""In-memory pipe-compatible native process; never spawns a child."""
import io


class NativeProcess:
    def __init__(self, stdout=b'{"ok":true}', stderr=b'', returncode=0):
        self.stdout = io.BytesIO(stdout)
        self.stderr = io.BytesIO(stderr)
        self.returncode = returncode

    def wait(self, timeout=None):
        return self.returncode

    def terminate(self):
        pass

    def kill(self):
        pass
