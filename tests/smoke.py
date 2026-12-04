"""End-to-end smoke check: short silent 360p MP4 using installed FFmpeg."""
import json, shutil, subprocess, tempfile
from pathlib import Path
import sys
import sqlite3
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from ai_roblox_studio.pipeline import enqueue, run_queue

assert shutil.which("ffmpeg"), "FFmpeg is required"
with tempfile.TemporaryDirectory() as td:
    db=Path(td)/"queue.sqlite3"
    jid=enqueue("Smoke Test",0.05,db)
    runs=run_queue(Path(td)/"renders",limit=1,path=db,quality="preview")
    result=runs[0]
    assert result.get("id")==jid and not result.get("error"),result
    video=Path(result["path"])
    assert video.exists() and video.stat().st_size>1000
    probe=subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","json",str(video)],capture_output=True,text=True,check=True)
    duration=float(json.loads(probe.stdout)["format"]["duration"])
    assert duration>=2.5,duration
    folder=Path(result["folder"])
    assert (folder/"captions.srt").exists()
    assert (folder/"storyboard.json").exists()
    assert len(list((folder/"references").glob("*.png")))>=4
    conn=sqlite3.connect(db)
    try: status=conn.execute("select status from jobs where id=?",(jid,)).fetchone()[0]
    finally: conn.close()
    assert status=="completed",status
    print(json.dumps({"status":"passed","queue_status":status,"mp4_bytes":video.stat().st_size,"duration_seconds":duration,"resolution":result["resolution"],"captions":True,"references":True}))
