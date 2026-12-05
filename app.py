from __future__ import annotations
import ast
import os
from pathlib import Path
import gradio as gr
from ai_roblox_studio.pipeline import storyboard, enqueue, run_queue

OUTPUT=os.getenv("OUTPUT_DIR","./outputs")
def preview(title,minutes,renderer):
    if renderer == "remotion-story":
        story_file = Path(__file__).parent / "stories" / "the_shadow_that_ran.py"
        tree = ast.parse(story_file.read_text(encoding="utf-8"))
        beats = next(ast.literal_eval(node.value) for node in tree.body
                     if isinstance(node, ast.Assign) and any(isinstance(target, ast.Name) and target.id == "BEATS" for target in node.targets))
        return {"title": "THE SHADOW THAT RAN", "target_duration_seconds": "35–45 (estimated; TTS timing is measured during render)", "format": "1080x1920 vertical", "beats": beats}, "هذه هي القصة المخصصة من Remotion؛ حقلا العنوان والمدة لا يغيرانها."
    if renderer == "remotion-demo":
        return {"title": "Archive preset story", "target_duration_seconds": 38.9, "format": "1080x1920 vertical", "story": "The archive's fixed sample; inputs do not change it."}, "عرض Remotion التجريبي الجاهز من الأرشيف."
    data=storyboard(title,minutes)
    return data, f"{len(data['scenes'])} مشاهد | {data['target_minutes']} دقيقة | قصة محلية مجانية"
def submit(title,minutes,quality,voice,renderer):
    jid=enqueue(title,minutes)
    done=run_queue(OUTPUT,limit=1,quality=quality,voice=voice,renderer=renderer)
    if done and done[0].get("error"): return f"فشلت المهمة {jid}: {done[0]['error']}",None
    detail = done[0].get("renderer", "") if done else ""
    return f"اكتملت المهمة {jid}" + (f" — {detail}" if detail else ""),done[0]["path"] if done else None

with gr.Blocks(title="AI Roblox Studio") as demo:
    gr.Markdown("# AI Roblox Studio\nأنشئ مشاهد Roblox سينمائية بأوضاع معبرة ومطر أو نار أو وهج. عند توفر Blender، يرندر المشروع بيئات وشخصيات 3D ثابتة ثم يضيف حركة كاميرا؛ تحريك الجسم ومزامنة الشفاه غير منفذين.")
    with gr.Row():
        title=gr.Textbox(label="عنوان الفيلم",value="The Lost Signal")
        minutes=gr.Number(label="المدة بالدقائق (العينة: 0.1)",value=0.1,minimum=0.05,maximum=10)
        quality=gr.Dropdown(["preview","1080p"],value="preview",label="الجودة")
        voice=gr.Dropdown(["none","edge"],value="none",label="التعليق الصوتي (edge يتطلب اتصالاً)")
        renderer=gr.Dropdown(["auto","blender","cards","remotion-demo","remotion-story"],value="auto",label="محرك المشاهد",info="remotion-demo للقصة الجاهزة؛ remotion-story لقصة The Shadow That Ran (نحو 40 ثانية، عمودي 9:16). العنوان والمدة لا يغيرانها.")
    with gr.Row():
        preview_btn=gr.Button("معاينة القصة")
        run_btn=gr.Button("إنشاء MP4")
    status=gr.Textbox(label="الحالة")
    story=gr.JSON(label="القصة واللقطات")
    video=gr.Video(label="الفيديو الناتج")
    preview_btn.click(preview,[title,minutes,renderer],[story,status])
    run_btn.click(submit,[title,minutes,quality,voice,renderer],[status,video])

if __name__=="__main__": demo.queue().launch(server_name="0.0.0.0",server_port=int(os.getenv("PORT","7860")),share=os.getenv("GRADIO_SHARE","false").lower()=="true")

