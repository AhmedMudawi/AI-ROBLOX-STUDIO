"""Procedural cinematic block-world still renderer, executed by Blender's Python."""
import argparse
import json
import math
import sys
import bpy
from mathutils import Vector


def material(name, color, emission=None, strength=0.0, roughness=0.78):
    m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True
    bs=m.node_tree.nodes.get("Principled BSDF"); bs.inputs["Base Color"].default_value=(*color,1); bs.inputs["Roughness"].default_value=roughness
    if emission:
        key="Emission Color" if "Emission Color" in bs.inputs else "Emission"
        bs.inputs[key].default_value=(*emission,1); bs.inputs["Emission Strength"].default_value=strength
    return m

def cube(name, loc, scale, mat, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o=bpy.context.object; o.name=name; o.dimensions=scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); o.data.materials.append(mat)
    if bevel:
        mod=o.modifiers.new("soft block edges","BEVEL"); mod.width=bevel; mod.segments=2
        o.modifiers.new("weighted corner normals","WEIGHTED_NORMAL")
    return o

def aim(obj, target):
    obj.rotation_euler=(Vector(target)-obj.location).to_track_quat("-Z","Y").to_euler()

def light(name, loc, color, energy, size, target):
    data=bpy.data.lights.new(name,"AREA"); data.energy=energy; data.color=color; data.shape="DISK"; data.size=size
    obj=bpy.data.objects.new(name,data); bpy.context.collection.objects.link(obj); obj.location=loc; aim(obj,target); return obj

def actor(name, x, body_color, hair_color, emotion, pose, mats):
    shirt=mats[body_color]; skin=mats["skin"]; hair=mats[hair_color]; white=mats["white"]; dark=mats["dark"]
    cube(name+" torso",(x,0,1.35),(1.05,.50,1.15),shirt,.055)
    cube(name+" head",(x,-.01,2.13),(.82,.70,.78),skin,.04)
    cube(name+" hair cap",(x,.00,2.52),(.86,.74,.20),hair,.035)
    cube(name+" hair fringe",(x,-.37,2.35),(.62,.08,.24),hair,.02)
    # Face pieces face toward the camera (-Y).
    for ex in (x-.18,x+.18): cube(name+" eye",(ex,-.371,2.18),(.085,.025,.10),dark,.008)
    mouthmat=mats["mouth"]
    if emotion=="happy":
        cube(name+" smile",(x,-.378,1.99),(.24,.025,.055),mouthmat,.02)
    elif emotion=="scared":
        bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=.09, location=(x,-.385,2.00)); bpy.context.object.name=name+" open mouth"; bpy.context.object.scale=(1,.3,1); bpy.context.object.data.materials.append(mouthmat)
        for ex in (x-.22,x+.22): cube(name+" raised brow",(ex,-.385,2.34),(.16,.03,.045),hair,.015)
    else:
        cube(name+" frown",(x,-.378,2.00),(.22,.025,.045),mouthmat,.01)
        for ex in (x-.20,x+.20): cube(name+" worried brow",(ex,-.385,2.33),(.15,.03,.04),hair,.01)
    # Squared limbs; pose changes create distinct readable silhouettes per shot.
    armrot=(-.42 if pose=="reach" else .2 if pose=="wave" else 0)
    for side,dx in (("L",-.68),("R",.68)):
        arm=cube(name+" arm "+side,(x+dx,0,1.44),(.34,.43,1.02),shirt,.035); arm.rotation_euler[1]=armrot if side=="R" else -armrot
        leg=cube(name+" leg "+side,(x+dx*.48,0,.43),(.40,.46,.82),mats["pants"],.025)
        if pose=="run" and side=="L": leg.rotation_euler[1]=-.24
        if pose=="run" and side=="R": leg.rotation_euler[1]=.24

def effect(kind, mats, center=(0,0,0)):
    if kind=="rain":
        for i in range(130):
            x=((i*37)%170)/25-3.4; y=((i*61)%190)/25-3.8; z=1.2+(i*29%80)/22
            o=cube("rain streak",(x,y,z),(.018,.018,.34),mats["rain"]); o.rotation_euler[0]=-.16
        for i in range(7):
            bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=.45, location=(-1.4+i*.42,.7,4.2+(i%2)*.10))
            o=bpy.context.object; o.name="storm cloud"; o.scale=(1.6,1.0,1.0); o.data.materials.append(mats["cloud"])
            bpy.ops.object.shade_smooth()
    elif kind=="fire":
        for i in range(16):
            x=-3.0+(i%8)*.8; z=.5+(i%4)*.36
            bpy.ops.mesh.primitive_cone_add(vertices=8, radius1=.18+(i%3)*.04, radius2=.02, depth=.7+(i%4)*.16, location=(x,.65,z))
            f=bpy.context.object; f.name="stylized flame"; f.data.materials.append(mats["fire"])
        for i in range(18):
            bpy.ops.mesh.primitive_uv_sphere_add(segments=10, ring_count=6, radius=.22, location=(-3.1+(i*23%160)/25,.9,1.0+(i*17%65)/18))
            o=bpy.context.object; o.name="soft smoke puff"; o.scale=(1.3,1,.8); o.data.materials.append(mats["smoke"])
        light("fire glow",(0,-1,1.6),(1,.18,.025),900,5,(0,0,1.5))
    elif kind=="magic":
        for i in range(48):
            ang=i*2.399; rad=1.0+(i%5)*.16; z=.45+(i*17%310)/100
            bpy.ops.mesh.primitive_uv_sphere_add(segments=8, ring_count=6, radius=.035+(i%3)*.012, location=(math.cos(ang)*rad,-.6+math.sin(ang)*rad,z))
            o=bpy.context.object; o.name="glowing sparkle"; o.data.materials.append(mats["sparkle"])
        bpy.ops.mesh.primitive_torus_add(major_radius=1.05, minor_radius=.035, major_segments=48, minor_segments=8, location=(0,-.1,.72), rotation=(math.radians(72),0,0))
        bpy.context.object.name="magic orbit"; bpy.context.object.data.materials.append(mats["sparkle"])

def build(data, output):
    bpy.ops.object.select_all(action="SELECT"); bpy.ops.object.delete(use_global=False)
    scene=bpy.context.scene; s=data["scene"]; idx=int(data.get("index",0)); kind=s.get("effect","rain")
    darksky=(.018,.025,.065) if kind!="fire" else (.16,.035,.012)
    world=bpy.data.worlds.new("cinematic sky") if not bpy.data.worlds else bpy.data.worlds[0]; scene.world=world; world.use_nodes=True
    world.node_tree.nodes["Background"].inputs[0].default_value=(*darksky,1); world.node_tree.nodes["Background"].inputs[1].default_value=.35
    colors={"skin":(.94,.72,.52),"hair":(.12,.035,.018),"white":(1,.96,.86),"dark":(.035,.025,.03),"mouth":(.18,.018,.025),"pants":(.10,.23,.43),"rain":(.18,.57,.93),"cloud":(.15,.20,.31),"fire":(1,.11,.012),"smoke":(.12,.10,.12),"sparkle":(.14,.83,1),"ground":(.055,.08,.14),"wall":(.24,.30,.39),"yellow":(.93,.55,.08),"teal":(.08,.56,.52),"building":(.12,.18,.28)}
    mats={k:material(k,v, emission=v if k in ("fire","sparkle") else None, strength=2.0 if k in ("fire","sparkle") else 0) for k,v in colors.items()}
    cube("stage",(0,1,-.15),(12,12,.3),mats["ground"])
    # Large blocky silhouettes add depth without using downloaded assets.
    for i in range(9):
        x=-7+i*1.75; h=1.8+(i*17%27)/10
        cube("harbor building",(x,3,h/2),(1.45,1.0,h),mats["building"],.04)
        for z in range(1,int(h),2): cube("lit window",(x,2.47,z),(.19,.03,.32),mats["yellow"],.01)
    cast=s.get("cast",["Mira","Tavi"]); pose=s.get("pose","reach"); emotion=s.get("emotion","scared")
    actor(cast[0],-.9,"teal","hair",emotion,pose,mats)
    if len(cast)>1: actor(cast[1],1.05,"yellow","hair","happy" if emotion!="scared" else "scared","wave",mats)
    effect(kind,mats)
    light("warm key",(-4,-5,7),(1,.73,.48) if kind=="fire" else (.68,.82,1),1150,5,(0,0,1.4))
    light("cool rim",(4,2,5),(.14,.45,1),1500,4,(0,0,1.7))
    light("soft fill",(1,-4,3),(.72,.86,1),350,4,(0,0,1.7))
    camdata=bpy.data.cameras.new("story camera"); cam=bpy.data.objects.new("story camera",camdata); scene.collection.objects.link(cam)
    cam.location=(.0,-8.5,3.4); aim(cam,(0,0,1.55)); camdata.lens=48 if s.get("shot_type")=="wide" else 56; scene.camera=cam
    scene.render.engine="CYCLES"; scene.cycles.samples=32; scene.cycles.device="CPU"
    # Kaggle's distro Blender can be compiled without OpenImageDenoiser (OIDN).
    # Keep denoising off so the renderer works across those builds.
    scene.cycles.use_denoising=False
    preview=data.get("quality")=="preview"
    scene.render.resolution_x=640 if preview else 1920; scene.render.resolution_y=360 if preview else 1080; scene.render.resolution_percentage=100
    scene.render.image_settings.file_format="PNG"; scene.render.film_transparent=False
    scene.view_settings.view_transform="Standard"; scene.view_settings.look="Medium High Contrast"; scene.view_settings.exposure=0; scene.view_settings.gamma=1
    scene.camera.data.dof.use_dof=False
    scene.render.filepath=output
    bpy.ops.render.render(write_still=True)

def main():
    args=sys.argv[sys.argv.index("--")+1:]
    p=argparse.ArgumentParser(); p.add_argument("--scene-json",required=True); p.add_argument("--output",required=True); a=p.parse_args(args)
    with open(a.scene_json,encoding="utf-8") as f: data=json.load(f)
    build(data,a.output)

if __name__=="__main__": main()

