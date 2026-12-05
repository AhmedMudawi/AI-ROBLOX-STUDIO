import argparse, json, os
from .pipeline import storyboard,render,enqueue,run_queue,daily_two

def main():
    ap=argparse.ArgumentParser(); ap.add_argument("--title",default="The Lost Signal"); ap.add_argument("--minutes",type=float,default=0.1); ap.add_argument("--output",default=os.getenv("OUTPUT_DIR","./outputs")); ap.add_argument("--quality",choices=["1080p","preview"],default="1080p"); ap.add_argument("--voice",choices=["none","edge"],default="none"); ap.add_argument("--story-provider",choices=["local","openai"],default="local"); ap.add_argument("--renderer",choices=["auto","blender","cards","remotion-demo","remotion-story"],default="auto"); ap.add_argument("--daily-two",action="store_true"); ap.add_argument("--queue",action="store_true")
    a=ap.parse_args()
    if a.daily_two:
        ids,runs=daily_two(a.output,a.minutes,quality=a.quality,voice=a.voice,story_backend=a.story_provider,renderer=a.renderer)
        result={"ids":ids,"runs":runs}
    elif a.queue: result=run_queue(a.output,limit=10,quality=a.quality,voice=a.voice,story_backend=a.story_provider,renderer=a.renderer)
    else:
        j=storyboard(a.title,a.minutes,provider=a.story_provider); result=render(j,a.output,a.quality,a.voice,a.renderer)
    print(json.dumps(result,ensure_ascii=False,indent=2))
if __name__=="__main__": main()

