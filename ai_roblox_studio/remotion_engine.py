"""Optional runner for the user-supplied Remotion Roblox demo project."""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import uuid
from pathlib import Path


def render_demo(output_dir: str | Path) -> dict:
    """Render the archive's bundled vertical sample story using Remotion."""
    configured = os.getenv("ROBLOX_REMOTION_DIR")
    if not configured:
        raise RuntimeError(
            "Remotion archive not configured. Extract roblox-engine.7z, install its "
            "Node dependencies, then set ROBLOX_REMOTION_DIR to the roblox-remotion folder. "
            "See README.md, section 'Remotion archive engine'."
        )

    engine = Path(configured).expanduser().resolve()
    required = [engine / "package.json", engine / "src" / "index.ts", engine / "src" / "story" / "currentStory.ts"]
    missing = [str(path) for path in required if not path.is_file()]
    if missing:
        raise RuntimeError("The extracted Remotion project is incomplete: " + ", ".join(missing))

    node = shutil.which("node")
    cli = engine / "node_modules" / "@remotion" / "cli" / "remotion-cli.js"
    if not node:
        raise RuntimeError("Node.js is missing. Install Node.js and npm, then follow the Kaggle setup in README.md.")
    if not cli.is_file():
        raise RuntimeError(f"Remotion packages are missing under {engine / 'node_modules'}. Run `npm ci` in that folder.")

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

