import os
import re
import shutil
import sys
from pathlib import Path
from typing import Iterator, Tuple


VALID_IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".tiff", ".tif", ".ico", ".avif"}
VALID_VIDEO_EXTENSIONS = {".mp4", ".mkv", ".avi", ".mov", ".webm", ".wmv", ".flv"}


def get_app_base_path() -> Path:
    """
    Returns the base path of the application, compatible with PyInstaller (frozen) 
    and development modes.
    """
    if getattr(sys, 'frozen', False):
        return Path(sys._MEIPASS)
    else:
        return Path(__file__).resolve().parent.parent


def get_app_data_path() -> Path:
    """Keep user files outside the temporary executable extraction directory."""
    override = os.getenv("PIXEL_FORGE_DATA_DIR")
    if override:
        return Path(override).expanduser().resolve()
    if getattr(sys, "frozen", False):
        if sys.platform == "darwin":
            return Path.home() / "Library" / "Application Support" / "Pixel Forge"
        if sys.platform.startswith("linux"):
            data_home = Path(os.getenv("XDG_DATA_HOME", ""))
            if not data_home.is_absolute():
                data_home = Path.home() / ".local" / "share"
            return data_home / "pixel-forge"
        return Path(os.getenv("LOCALAPPDATA", str(Path.home()))) / "PixelForge"
    return get_app_base_path()


def find_media_tool(name: str) -> str | None:
    filename = f"{name}.exe" if sys.platform == "win32" else name
    bundled = get_app_base_path() / "bin" / filename
    if bundled.is_file() and os.access(bundled, os.X_OK):
        return str(bundled)
    search_path = os.get_exec_path()
    if sys.platform == "darwin":
        # Finder launches apps without loading the user's shell profile.
        search_path.extend(("/opt/homebrew/bin", "/usr/local/bin", "/opt/local/bin"))
    return shutil.which(name, path=os.pathsep.join(search_path))


def external_program_env() -> dict[str, str] | None:
    if not (getattr(sys, "frozen", False) and sys.platform.startswith("linux")):
        return None
    env = os.environ.copy()
    # System programs must load their own libraries, not PyInstaller's copies.
    if "LD_LIBRARY_PATH_ORIG" in env:
        env["LD_LIBRARY_PATH"] = env.pop("LD_LIBRARY_PATH_ORIG")
    else:
        env.pop("LD_LIBRARY_PATH", None)
    return env


def unique_output_path(directory: Path, filename: str) -> Path:
    """Reserve a destination atomically, preserving existing files and originals."""
    candidate = directory / filename
    index = 1
    while True:
        try:
            with candidate.open("xb"):
                pass
            return candidate
        except FileExistsError:
            candidate = directory / f"{Path(filename).stem}_{index}{Path(filename).suffix}"
            index += 1


def to_windows_long_path(path: Path | str) -> str:
    """
    Converts a path to the Windows extended path format (\\\\?\\) to support long paths.
    Only applies on Windows and if the path is absolute.
    """
    path_str = str(path)
    if sys.platform != "win32":
        return path_str
    
    if path_str.startswith("\\\\?\\"):
        return path_str
        
    # Must be absolute for this to work
    p = Path(path_str).resolve()
    abs_path = str(p)
    
    if not abs_path.startswith("\\\\?\\"):
        return f"\\\\?\\{abs_path}"
    return abs_path


def sanitize_filename(filename: str) -> str:
    """
    Sanitize the filename to prevent directory traversal and invalid characters.
    Removes directory separators and keeps only safe characters.
    """
    # Remove path information
    filename = Path(filename).name
    # Remove potentially dangerous characters
    filename = re.sub(r'[<>:"/\\|?*]', '', filename)
    # Remove control characters
    filename = "".join(ch for ch in filename if ord(ch) >= 32)
    return filename.strip()


def normalize_path(path_str: str | Path) -> Path:
    path = Path(path_str).expanduser()
    return path.resolve()


def ensure_directory(path_str: str | Path) -> Path:
    directory = normalize_path(path_str)
    directory.mkdir(parents=True, exist_ok=True)
    return directory


def _is_visible_relative_path(path: Path) -> bool:
    return all(part and not part.startswith(".") for part in path.parts)


def iter_image_files(root_dir: str | Path) -> Iterator[Path]:
    directory = normalize_path(root_dir)
    if not directory.exists() or not directory.is_dir():
        raise ValueError("Diretório de origem inválido")
    for path in directory.rglob("*"):
        relative = path.relative_to(directory)
        if not _is_visible_relative_path(relative) or not path.resolve().is_relative_to(directory):
            continue
        if path.is_file() and is_supported_image_extension(path.name):
            yield path


def iter_video_files(root_dir: str | Path) -> Iterator[Path]:
    directory = normalize_path(root_dir)
    if not directory.exists() or not directory.is_dir():
        raise ValueError("Diretório de origem inválido")
    for path in directory.rglob("*"):
        relative = path.relative_to(directory)
        if not _is_visible_relative_path(relative) or not path.resolve().is_relative_to(directory):
            continue
        if path.is_file() and is_supported_video_extension(path.name):
            yield path


def is_supported_image_extension(filename: str) -> bool:
    return Path(filename).suffix.lower() in VALID_IMAGE_EXTENSIONS

def is_supported_video_extension(filename: str) -> bool:
    return Path(filename).suffix.lower() in VALID_VIDEO_EXTENSIONS


def clamp_quality(value: int) -> int:
    if value < 0:
        return 0
    if value > 100:
        return 100
    return value


def compute_new_size(original_width: int, original_height: int, target_width: int | None, target_height: int | None) -> Tuple[int, int]:
    if target_width is None and target_height is None:
        return original_width, original_height
    if target_width is not None and target_height is not None:
        width = max(1, target_width)
        height = max(1, target_height)
        return width, height
    if target_width is not None:
        width = max(1, target_width)
        ratio = width / float(original_width)
        height = max(1, int(original_height * ratio))
        return width, height
    assert target_height is not None
    height = max(1, target_height)
    ratio = height / float(original_height)
    width = max(1, int(original_width * ratio))
    return width, height
