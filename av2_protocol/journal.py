import hashlib
import json
import os
import tempfile
from pathlib import Path


class JournalError(RuntimeError):
    pass


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


class Journal:
    """A single-writer, checksummed JSON snapshot with an event journal."""

    def __init__(self, path):
        self.path = Path(path)
        self.lock = self.path.with_suffix(self.path.suffix + ".lock")
        self.data = None
        self.writer = None
        self.session = None

    def __enter__(self):
        try:
            self.writer = os.open(self.lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        except FileExistsError as error:
            raise JournalError("writer already owns journal") from error
        try:
            if self.path.exists():
                wrapper = json.loads(self.path.read_bytes())
                self.data = wrapper["data"]
                if wrapper["sha256"] != hashlib.sha256(canonical(self.data)).hexdigest():
                    raise JournalError("checkpoint checksum mismatch")
                if self.data["version"] != 1 or not isinstance(self.data["events"], list):
                    raise JournalError("unsupported checkpoint schema")
            else:
                self.data = {"version": 1, "events": [], "assignment": None, "operations": {}}
        except (OSError, ValueError, KeyError, TypeError, JournalError) as error:
            self.__exit__(None, None, None)
            raise JournalError("checkpoint unavailable or corrupt") from error
        self.session = object()
        return self

    def __exit__(self, *_):
        self.session = None
        if self.writer is not None:
            os.close(self.writer)
            self.writer = None
            self.lock.unlink()

    def require_usable(self, session=None):
        if self.writer is None or self.session is None or (session is not None and session is not self.session):
            raise JournalError("journal session invalid; reopen and reconcile")

    def save(self):
        self.require_usable()
        try:
            self._write_snapshot()
        except BaseException:
            self.session = None
            raise

    def _write_snapshot(self):
        wrapper = {"data": self.data, "sha256": hashlib.sha256(canonical(self.data)).hexdigest()}
        temp_path = None
        try:
            with tempfile.NamedTemporaryFile(dir=self.path.parent, prefix=".checkpoint-", delete=False) as stream:
                temp_path = Path(stream.name)
                stream.write(canonical(wrapper) + b"\n")
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(temp_path, self.path)
            if os.name == "posix":
                directory = os.open(self.path.parent, os.O_RDONLY)
                try:
                    os.fsync(directory)
                finally:
                    os.close(directory)
        finally:
            if temp_path is not None and temp_path.exists():
                temp_path.unlink()

    def event(self, kind, **details):
        self.require_usable()
        self.data["events"].append({"kind": kind, **details})
        self.save()
