"""Smoke-test the packaged runtime, serving UI and converting real media."""
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import time
from urllib.error import URLError
from urllib.request import urlopen

import httpx
from PIL import Image


def main():
    executable = Path(sys.argv[1]).resolve()
    version = json.loads(Path("package.json").read_text(encoding="utf-8"))["version"]
    with TemporaryDirectory(prefix="pixel-forge-smoke-") as temporary:
        root = Path(temporary)
        env = {**os.environ, "PIXEL_FORGE_DATA_DIR": str(root / "data"), "PIXEL_FORGE_DISABLE_SENTINEL": "1"}
        subprocess.run([str(executable), "--check-python", "--check-ffmpeg"], env=env, check=True, timeout=60)
        log = root / "server.log"
        with log.open("w", encoding="utf-8") as stream:
            process = subprocess.Popen([str(executable), "--no-browser"], cwd=root, env=env, stdout=stream, stderr=stream)
            try:
                verify_runtime(process, root, version)
            except Exception:
                print(log.read_text(encoding="utf-8", errors="replace"))
                raise
            finally:
                if process.poll() is None:
                    if sys.platform == "win32":
                        subprocess.run(["taskkill.exe", "/PID", str(process.pid), "/T", "/F"],
                                       check=True, capture_output=True)
                    else:
                        process.terminate()
                    try:
                        process.wait(timeout=15)
                    except subprocess.TimeoutExpired:
                        process.kill()
                        process.wait()


def verify_runtime(process, root, version):
    base = "http://127.0.0.1:8000"
    for _ in range(120):
        if process.poll() is not None:
            raise RuntimeError(f"Packaged process stopped with status {process.returncode}")
        try:
            with urlopen(f"{base}/openapi.json", timeout=2) as response:
                assert json.load(response)["info"]["version"] == version
            break
        except URLError:
            time.sleep(0.25)
    else:
        raise RuntimeError("Packaged server did not become ready")

    image_path = root / "source.png"
    video_path = root / "source.mp4"
    Image.new("RGBA", (64, 64), (20, 100, 60, 128)).save(image_path)
    subprocess.run([
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-f", "lavfi", "-i",
        "color=c=green:s=64x64:d=0.5", "-c:v", "mpeg4", str(video_path),
    ], check=True, timeout=30)
    with httpx.Client(base_url=base, timeout=30, trust_env=False) as client:
        assert f"app.css?v={version}" in client.get("/").raise_for_status().text
        client.get("/images/logo-dark.png").raise_for_status()
        client.get("/static/styles/app.css").raise_for_status()

        image = convert(client, "/process", image_path, "png", "image/png")
        with Image.open(image) as converted:
            assert converted.getpixel((16, 16))[3] == 128
        video = convert(client, "/process-video", video_path, "mp4", "video/mp4")
        assert video.stat().st_size > 0
        subprocess.run(["ffprobe", "-v", "error", str(video)], check=True, timeout=30)


def convert(client, endpoint, source, format_name, content_type):
    with source.open("rb") as stream:
        result = client.post(endpoint, data={
            "mode": "upload", "target_format": format_name, "quality": "80", "output_dir": "output/smoke",
        }, files={"files": (source.name, stream, content_type)}).raise_for_status().json()
    assert result["processed_count"] == 1, result
    return Path(result["results"][0]["processed"])


if __name__ == "__main__":
    main()
