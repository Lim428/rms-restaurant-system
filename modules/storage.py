# modules/storage.py
from __future__ import annotations
import json, os, time, shutil
from pathlib import Path
from typing import Any

# Data folders
DATA_DIR = Path("data")
UPLOAD_DIR = DATA_DIR / "uploads"
DATA_DIR.mkdir(parents=True, exist_ok=True)
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

def jread(path: Path | str, default: Any) -> Any:
    """Read JSON file; return default if missing or invalid."""
    p = Path(path)
    try:
        with p.open("r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return default
    except json.JSONDecodeError:
        # Corrupted/empty file — keep app running with default
        return default
    except Exception:
        # Any other transient read issue
        return default

def _atomic_write(src_tmp: Path, dest: Path, attempts: int = 5, sleep_s: float = 0.25) -> None:
    """
    Windows-safe atomic-ish replace:
    - Try os.replace
    - If PermissionError (locked), try removing dest then replace
    - Retry a few times with small sleeps
    - Final fallback: copy over and remove tmp
    """
    last_err: Exception | None = None
    for i in range(attempts):
        try:
            os.replace(src_tmp, dest)  # atomic on Windows when unlocked
            return
        except PermissionError as e:
            last_err = e
            # Try unlink then replace (some AV/indexers keep a read lock)
            try:
                if dest.exists():
                    dest.unlink()
                os.replace(src_tmp, dest)
                return
            except Exception as inner:
                last_err = inner
                time.sleep(sleep_s)
        except Exception as e:
            last_err = e
            time.sleep(sleep_s)

    # Final fallback to keep app responsive
    try:
        shutil.copyfile(src_tmp, dest)
        src_tmp.unlink(missing_ok=True)
        return
    except Exception as e:
        # Clean up temp if we failed entirely, then re-raise the most relevant error
        try:
            src_tmp.unlink(missing_ok=True)
        except Exception:
            pass
        raise last_err or e

def jwrite(path: Path | str, data: Any) -> None:
    """
    Robust JSON writer: writes to a unique temp file, fsyncs, then Windows-safe replace.
    Avoids PermissionError: [WinError 5] during os.replace on Windows.
    """
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)

    # Unique temp file alongside target (helps with cross-volume issues)
    tmp = p.with_suffix(p.suffix + f".tmp.{os.getpid()}.{int(time.time()*1000)}")

    # Write to temp first
    with tmp.open("w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.flush()
        try:
            os.fsync(f.fileno())
        except Exception:
            # fsync may not be available on some platforms; ignore
            pass

    # Replace with retries (Windows-safe)
    _atomic_write(tmp, p)
