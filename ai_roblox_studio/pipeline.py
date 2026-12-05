from __future__ import annotations
import json, os, shutil, sqlite3, subprocess, textwrap, uuid
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from .providers import story_provider

ROOT = Path(__file__).resolve().parents[1]
@contextmanager
def _connect(path):
    conn=sqlite3.connect(path)
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()

def _font(size):
    for f in ["/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "C:/Windows/Fonts/arial.ttf"]:
        if Path(f).exists(): return ImageFont.truetype(f, size)
    return ImageFont.load_default()

def storyboard(title: str, minutes: float, scene_count: int = 6, provider="local") -> dict:
    if not 0.05 <= float(minutes) <= 10: raise ValueError("minutes must be between 0.05 and 10")
    count=max(2, min(40, int(scene_count)))
    premise=story_provider(provider).generate(title, minutes, count)
    characters=[{"name":"Mira","role":"curious builder","color":"#F4B942"},{"name":"Tavi","role":"careful navigator","color":"#4DB6AC"}]
    locations=["Neon Harbor","Skybridge","Signal Tower"]
    beats=["Rain crashes around a strange beacon at the harbor.","Mira reaches through the smoky glow to rescue Tavi.","A sparkling portal opens above the skybridge.","The friends race together through the storm.","A hidden garden lights up beneath the tower.","They bring the beacon home and celebrate its message."]
    effects=["rain","fire","magic","rain","magic","magic"]
    emotions=["scared","scared","happy","worried","happy","happy"]
    poses=["reach","reach","wave","run","wave","wave"]
    scenes=[]
    total=max(3, round(float(minutes)*60))
    for i in range(count):
        scenes.append({"id":i+1,"location":locations[i%len(locations)],"beat":beats[i%len(beats)],"duration_seconds":round(total/count,3),"dialogue":f"{characters[i%2]['name']}: {beats[i%len(beats)]}","camera":"slow push-in" if i%2==0 else "gentle pan","effect":effects[i%len(effects)],"emotion":emotions[i%len(emotions)],"pose":poses[i%len(poses)],"shot_type":"close" if i%3 else "wide","cast":[characters[0]["name"],characters[1]["name"]]})
    return {"title":title,"logline":premise["logline"],"provider":premise["provider"],"target_minutes":float(minutes),"characters":characters,"environments":[{"name":x,"style":"procedural neon block world","license":"MIT project-generated"} for x in locations],"scenes":scenes,"audio":{"voice":"optional Edge TTS","lip_sync":"not implemented","music":"procedural ambient tone"}}

def make_reference(path: Path, name: str, color: str, kind="character"):
    im=Image.new("RGB",(512,512),(20,30,58)); d=ImageDraw.Draw(im)
    d.ellipse((60,60,450,450),fill="#172D4F",outline="#62D8D0",width=5)
    if kind=="character":
        d.rounded_rectangle((180,115,330,265),radius=18,fill=color,outline="white",width=4)
        d.rectangle((193,160,211,176),fill="white"); d.rectangle((292,160,310,176),fill="white")
        d.rounded_rectangle((155,270,355,420),radius=12,fill=color,outline="white",width=4)
    else:
        for x,y,s in [(95,260,90),(250,160,125),(340,290,75)]: d.rectangle((x,y,x+s,y+s),fill=color,outline="white",width=3)
    d.text((32,460),name,font=_font(24),fill="white")
    im.save(path)

def _scene_image(scene, path, index):
    w,h=1280,720; im=Image.new("RGB",(w,h)); px=im.load()
    for y in range(h):
        t=y/h; c=(int(7+20*t),int(18+30*t),int(48+45*t))
        for x in range(w): px[x,y]=c
    d=ImageDraw.Draw(im)
    for i in range(18):
        x=(i*97+index*43)%w; y=(i*53+index*29)%370
        d.rectangle((x,y,x+26,y+26),fill=(30+(i*9)%50,75+(i*7)%80,120+(i*11)%100))
    d.rectangle((0,515,w,h),fill="#13233C")
    d.polygon([(0,565),(240,420),(420,565)],fill="#214A67"); d.polygon([(730,560),(1000,355),(1280,560)],fill="#1B3C62")
    colors=["#F4B942","#4DB6AC"]; x=490+(index%3)*110
    d.rounded_rectangle((x,350,x+105,470),radius=12,fill=colors[index%2],outline="white",width=3)
    d.rounded_rectangle((x+18,285,x+88,355),radius=12,fill=colors[index%2],outline="white",width=3)
    d.rectangle((x+28,312,x+39,324),fill="white"); d.rectangle((x+66,312,x+77,324),fill="white")
    d.rounded_rectangle((55,45,1220,155),radius=18,fill=(5,12,30),outline="#62D8D0",width=2)
    d.text((80,62),scene["location"],font=_font(34),fill="#62D8D0")
    wrapped=textwrap.wrap(scene["beat"],70)
    for n,line in enumerate(wrapped[:2]): d.text((80,108+n*34),line,font=_font(25),fill="white")
    im.save(path)

def _srt(scenes, target):
    pos=0; rows=[]
    def ts(sec):
        ms=round(sec*1000); h,ms=divmod(ms,3600000); m,ms=divmod(ms,60000); s,ms=divmod(ms,1000)
        return f"{h:02}:{m:02}:{s:02},{ms:03}"
    for i,s in enumerate(scenes,1):
        end=pos+s["duration_seconds"]; rows += [str(i),f"{ts(pos)} --> {ts(end)}",s["dialogue"],""]; pos=end
    target.write_text("\n".join(rows),encoding="utf-8")

def render(job: dict, output_dir: str|Path, quality="1080p", voice="none", renderer="auto") -> dict:
    if renderer == "remotion-story":
        from .remotion_engine import render_authored_short
        return render_authored_short(output_dir)
    if renderer == "remotion-demo":
        from .remotion_engine import render_demo
        return render_demo(output_dir)
    if renderer not in ("auto", "blender", "cards"):
        raise ValueError("renderer must be auto, blender, cards, remotion-demo, or remotion-story")
    out=Path(output_dir).resolve(); out.mkdir(parents=True,exist_ok=True); jid=job.get("id",uuid.uuid4().hex[:10]); folder=out/jid
    folder.mkdir(parents=True,exist_ok=True); refs=folder/"references"; refs.mkdir(exist_ok=True)
    for c in job["characters"]: make_reference(refs/(c["name"].lower()+".png"),c["name"],c["color"])
    for e in job["environments"]: make_reference(refs/(e["name"].lower().replace(" ","_")+".png"),e["name"],"#62D8D0","environment")
    job["assets"]={"characters":[{"name":c["name"],"source":"procedural generator","license":"MIT"} for c in job["characters"]],"environments":[{"name":e["name"],"source":"procedural generator","license":"MIT"} for e in job["environments"]]}
    (folder/"storyboard.json").write_text(json.dumps(job,ensure_ascii=False,indent=2),encoding="utf-8")
    frames=folder/"frames"; frames.mkdir(exist_ok=True)
    blender=shutil.which("blender")
    if renderer=="blender" and not blender: raise RuntimeError("Blender is not installed. In Kaggle, run: apt-get update && apt-get install -y blender")
    use_blender=renderer=="blender" or (renderer=="auto" and bool(blender))
    for i,s in enumerate(job["scenes"]):
        dest=frames/f"scene_{i:03}.png"
        if use_blender:
            scene_json=folder/f"scene_{i:03}.json"
            scene_json.write_text(json.dumps({"scene":s,"index":i,"quality":quality},ensure_ascii=False),encoding="utf-8")
            script=Path(__file__).with_name("blender_scene.py")
            subprocess.run([blender,"--background","--python",str(script),"--","--scene-json",str(scene_json),"--output",str(dest)],check=True)
        else: _scene_image(s,dest,i)
    _srt(job["scenes"],folder/"captions.srt")
    # Still-based camera movement is encoded as a light zoom/pan slideshow.
    duration=sum(s["duration_seconds"] for s in job["scenes"])
    fps=24 if quality=="1080p" else 12
    width,height=(1920,1080) if quality=="1080p" else (640,360)
    concat=folder/"concat.txt"
    lines=[]
    for i,s in enumerate(job["scenes"]):
        src=frames/f"scene_{i:03}.png"; temp=folder/f"clip_{i:03}.mp4"
        frames_n=max(1,round(s["duration_seconds"]*fps))
        vf=f"scale={width}:{height}:force_original_aspect_ratio=increase,crop={width}:{height},zoompan=z='min(zoom+0.0005,1.08)':d={frames_n}:s={width}x{height}:fps={fps},format=yuv420p"
        cmd=["ffmpeg","-hide_banner","-loglevel","error","-y","-loop","1","-i",str(src),"-vf",vf,"-frames:v",str(frames_n),"-an","-c:v","libx264","-preset","ultrafast","-crf","25",str(temp)]
        subprocess.run(cmd,check=True)
        lines.append(f"file '{temp.as_posix()}'")
    concat.write_text("\n".join(lines)+"\n",encoding="utf-8")
    mp4=folder/(jid+".mp4")
    audio_input=None
    if voice=="edge":
        try:
            import asyncio, edge_tts
            async def tts():
                text=" ".join(x["dialogue"] for x in job["scenes"])
                await edge_tts.Communicate(text,"en-US-AriaNeural").save(str(folder/"narration.mp3"))
            asyncio.run(tts())
            audio_input=folder/"narration.mp3"
            (folder/"audio_status.txt").write_text("Edge TTS narration mixed into the video. Check provider terms and availability.",encoding="utf-8")
        except Exception as ex: (folder/"audio_status.txt").write_text(f"TTS unavailable: {ex}",encoding="utf-8")
    if audio_input:
        command=["ffmpeg","-hide_banner","-loglevel","error","-y","-f","concat","-safe","0","-i",str(concat),"-i",str(audio_input),"-filter_complex",f"[1:a]apad,atrim=duration={duration}[a]","-map","0:v:0","-map","[a]","-c:v","copy","-c:a","aac","-t",str(duration),"-movflags","+faststart",str(mp4)]
    else:
        # A quiet generated drone gives the free path an audio track without third-party assets.
        command=["ffmpeg","-hide_banner","-loglevel","error","-y","-f","concat","-safe","0","-i",str(concat),"-f","lavfi","-i",f"sine=frequency=110:sample_rate=44100","-filter_complex","[1:a]volume=0.025[a]","-map","0:v:0","-map","[a]","-c:v","copy","-c:a","aac","-t",str(duration),"-movflags","+faststart",str(mp4)]
    subprocess.run(command,check=True)
    render_mode="Blender 3D stills + camera motion" if use_blender else "2D scene cards + camera motion"
    (folder/"render_report.json").write_text(json.dumps({"status":"completed","duration_seconds":duration,"resolution":f"{width}x{height}","video":mp4.name,"renderer":render_mode,"audio":"Edge TTS narration" if audio_input else "generated ambient tone","lip_sync":"not implemented","quality_limit":"characters are posed stills; camera motion is applied in FFmpeg"},indent=2),encoding="utf-8")
    return {"id":jid,"path":str(mp4),"folder":str(folder),"duration_seconds":duration,"resolution":f"{width}x{height}","renderer":render_mode}

def db_path(): return Path(os.getenv("DATABASE_PATH",str(ROOT/"studio.sqlite3")))
def init_db(path=None):
    p=Path(path or db_path()); p.parent.mkdir(parents=True,exist_ok=True)
    with _connect(p) as c: c.execute("create table if not exists jobs (id text primary key, title text, minutes real, status text, created_at text, result text, error text)")
    return p
def enqueue(title,minutes,path=None):
    p=init_db(path); jid=uuid.uuid4().hex[:10]
    with _connect(p) as c: c.execute("insert into jobs values (?,?,?,?,?,?,?)",(jid,title,float(minutes),"queued",datetime.now(timezone.utc).isoformat(),None,None))
    return jid
def run_queue(output_dir,limit=1,path=None,quality="1080p",voice="none",story_backend="local",renderer="auto"):
    p=init_db(path); results=[]
    with _connect(p) as c:
        c.execute("update jobs set status='queued',error='resumed after interrupted session' where status='running'")
    for _ in range(limit):
        with _connect(p) as c:
            row=c.execute("select id,title,minutes from jobs where status='queued' order by created_at limit 1").fetchone()
            if not row: break
            c.execute("update jobs set status='running' where id=?",(row[0],))
        jid,title,minutes=row
        try:
            job=storyboard(title,minutes,provider=story_backend); job["id"]=jid; result=render(job,output_dir,quality,voice,renderer)
            with _connect(p) as c: c.execute("update jobs set status='completed',result=?,error=null where id=?",(json.dumps(result),jid))
            results.append(result)
        except Exception as e:
            with _connect(p) as c: c.execute("update jobs set status='failed',error=? where id=?",(str(e),jid))
            results.append({"id":jid,"error":str(e)})
    return results
def daily_two(output_dir,minutes=8,path=None,quality="1080p",voice="none",story_backend="local",renderer="auto"):
    if renderer in ("remotion-demo", "remotion-story"): raise ValueError("The Remotion options render one prepared short, so they cannot produce two different daily stories. Use auto or blender.")
    stamp=datetime.now().strftime("%Y%m%d")
    ids=[enqueue(f"Daily Signal {stamp} A",minutes,path),enqueue(f"Daily Signal {stamp} B",minutes,path)]
    return ids,run_queue(output_dir,limit=2,path=path,quality=quality,voice=voice,story_backend=story_backend,renderer=renderer)

