from __future__ import annotations
import os
import gradio as gr
from ai_roblox_studio.pipeline import storyboard, enqueue, run_queue

OUTPUT=os.getenv("OUTPUT_DIR","./outputs")
def preview(title,minutes):
    data=storyboard(title,minutes)
    return data, f"{len(data['scenes'])} مشاهد | {data['target_minutes']} دقيقة | قصة محلية مجانية"
def submit(title,minutes,quality,voice):
    jid=enqueue(title,minutes)
    done=run_queue(OUTPUT,limit=1,quality=quality,voice=voice)
    if done and done[0].get("error"): return f"فشلت المهمة {jid}: {done[0]['error']}",None
    return f"اكتملت المهمة {jid}",done[0]["path"] if done else None

with gr.Blocks(title="AI Roblox Studio") as demo:
    gr.Markdown("# AI Roblox Studio\nأنشئ عينة سينمائية تجريبية. المسار المجاني ينتج مشاهد إجرائية ثنائية الأبعاد مع حركة كاميرا؛ الصوت الصامت افتراضي، ومزامنة الشفاه غير منفذة.")
    with gr.Row():
        title=gr.Textbox(label="عنوان الفيلم",value="The Lost Signal")
        minutes=gr.Number(label="المدة بالدقائق (العينة: 0.1)",value=0.1,minimum=0.05,maximum=10)
        quality=gr.Dropdown(["preview","1080p"],value="preview",label="الجودة")
        voice=gr.Dropdown(["none","edge"],value="none",label="التعليق الصوتي (edge يتطلب اتصالاً)")
    with gr.Row():
        preview_btn=gr.Button("معاينة القصة")
        run_btn=gr.Button("إنشاء MP4")
    status=gr.Textbox(label="الحالة")
    story=gr.JSON(label="القصة واللقطات")
    video=gr.Video(label="الفيديو الناتج")
    preview_btn.click(preview,[title,minutes],[story,status])
    run_btn.click(submit,[title,minutes,quality,voice],[status,video])

if __name__=="__main__": demo.queue().launch(server_name="0.0.0.0",server_port=int(os.getenv("PORT","7860")),share=os.getenv("GRADIO_SHARE","false").lower()=="true")
