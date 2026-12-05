"""Optional runner for the user-supplied Remotion Roblox demo project."""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import uuid
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def _engine_dir() -> Path:
    configured = os.getenv("ROBLOX_REMOTION_DIR")
    if not configured:
        raise RuntimeError(
            "Remotion archive not configured. Attach and extract roblox-engine.7z, install its "
            "Node/Python dependencies, then set ROBLOX_REMOTION_DIR. See the Kaggle setup in README.md."
        )
    return Path(configured).expanduser().resolve()


def _check_engine(engine: Path, *, needs_kokoro: bool) -> tuple[str, Path]:
    required = [engine / "package.json", engine / "src" / "index.ts", engine / "src" / "story" / "currentStory.ts"]
    if needs_kokoro:
        required += [engine / "scripts" / "make_short.py", engine / "models" / "kokoro-v1.0.onnx", engine / "models" / "voices-v1.0.bin"]
    missing = [str(path) for path in required if not path.is_file()]
    if missing:
        raise RuntimeError("The extracted Remotion project is incomplete: " + ", ".join(missing))
    node = shutil.which("node")
    cli = engine / "node_modules" / "@remotion" / "cli" / "remotion-cli.js"
    if not node:
        raise RuntimeError("Node.js is missing. Install Node.js and npm, then follow the Kaggle setup in README.md.")
    if not cli.is_file():
        raise RuntimeError(f"Remotion packages are missing under {engine / 'node_modules'}. Run `npm ci` in that folder.")
    return node, cli


def render_demo(output_dir: str | Path) -> dict:
    """Render the archive's bundled vertical sample story using Remotion."""
    engine = _engine_dir()
    node, cli = _check_engine(engine, needs_kokoro=False)

    output = Path(output_dir).expanduser().resolve()
    output.mkdir(parents=True, exist_ok=True)
    job_id = "remotion-" + uuid.uuid4().hex[:10]
    video = output / f"{job_id}.mp4"
    bundle = engine / "out" / "ai-roblox-studio-bundle"
    bundle.parent.mkdir(parents=True, exist_ok=True)

    # These commands render the archive's preset composition. It is not wired to
    # the project's generated title/storyboard yet.
    subprocess.run(
        [node, str(cli), "bundle", "src/index.ts", f"--out-dir={bundle}"],
        cwd=engine,
        check=True,
    )
    subprocess.run(
        [node, str(cli), "render", str(bundle), "RobloxShort", str(video), "--gl=angle", "--concurrency=1"],
        cwd=engine,
        check=True,
    )

    cues_path = engine / "public" / "kokoro-cues.json"
    duration = 1166 / 30
    if cues_path.is_file():
        try:
            duration = float(json.loads(cues_path.read_text(encoding="utf-8")).get("durationSeconds", duration))
        except (ValueError, OSError, TypeError):
            pass
    report = {
        "status": "completed",
        "renderer": "Remotion archive demo",
        "video": video.name,
        "duration_seconds": duration,
        "resolution": "1080x1920",
        "story": "The archive's fixed sample story; the Gradio title and storyboard are not passed into this engine.",
        "audio_asset_license": "Not verified; review the archive's soundtrack/model rights before publishing.",
    }
    (output / f"{job_id}.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    return {"id": job_id, "path": str(video), "folder": str(output), "duration_seconds": duration,
            "resolution": "1080x1920", "renderer": "Remotion archive demo (fixed story)"}


def render_authored_short(output_dir: str | Path) -> dict:
    """Build and render the project's authored short with the archive pipeline."""
    engine = _engine_dir()
    _check_engine(engine, needs_kokoro=True)
    story = PROJECT_ROOT / "stories" / "the_shadow_that_ran.py"
    if not story.is_file():
        raise RuntimeError(f"Authored story file is missing: {story}")

    python = shutil.which("python") or sys.executable
    try:
        import kokoro_onnx  # noqa: F401
    except ImportError as exc:
        raise RuntimeError("Install the optional Remotion voice package with `pip install kokoro-onnx`.") from exc

    engine_stories = engine / "stories"
    engine_stories.mkdir(parents=True, exist_ok=True)
    staged_story = engine_stories / story.name
    shutil.copy2(story, staged_story)
    slug = story.stem
    subprocess.run(
        [python, "scripts/make_short.py", f"stories/{story.name}", "--stills", "--render"],
        cwd=engine,
        check=True,
    )

    rendered = engine / "out" / f"{slug}.mp4"
    if not rendered.is_file():
        raise RuntimeError(f"Remotion finished without creating the expected video: {rendered}")
    output = Path(output_dir).expanduser().resolve()
    output.mkdir(parents=True, exist_ok=True)
    job_id = "remotion-story-" + uuid.uuid4().hex[:10]
    video = output / f"{job_id}.mp4"
    shutil.copy2(rendered, video)

    preview_source = engine / "out" / "preview" / slug
    preview = output / f"{job_id}-preview"
    if preview_source.is_dir():
        shutil.copytree(preview_source, preview, dirs_exist_ok=True)
    cues_path = engine / "public" / "kokoro-cues.json"
    duration = None
    if cues_path.is_file():
        try:
            duration = float(json.loads(cues_path.read_text(encoding="utf-8")).get("durationSeconds"))
        except (ValueError, OSError, TypeError):
            pass
    report = {
        "status": "completed",
        "renderer": "Remotion authored short",
        "story": story.name,
        "video": video.name,
        "duration_seconds": duration,
        "resolution": "1080x1920",
        "music": "None; generated speech and procedural sound effects only.",
        "voice_model_license": "Review the supplied Kokoro model/voice terms before publishing.",
        "preview_folder": preview.name if preview.is_dir() else None,
    }
    (output / f"{job_id}.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    return {"id": job_id, "path": str(video), "folder": str(output), "duration_seconds": duration,
            "resolution": "1080x1920", "renderer": "Remotion story: The Shadow That Ran"}

