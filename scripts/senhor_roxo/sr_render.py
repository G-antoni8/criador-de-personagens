import bpy, mathutils
sc=bpy.context.scene; ob=bpy.data.objects[OBJ]
prev=(sc.render.engine, sc.render.resolution_x, sc.render.resolution_y, sc.render.filepath, sc.camera)
hid={o.name:o.hide_render for o in sc.objects}
vis_prev=ob.hide_get()
for o in sc.objects: o.hide_render = o.name not in SHOWL
cam_d=bpy.data.cameras.new("TmpCam"); cam=bpy.data.objects.new("TmpCam",cam_d); sc.collection.objects.link(cam)
cam_d.type='ORTHO'; cam_d.ortho_scale=SCALE
sc.camera=cam; sc.render.engine="BLENDER_WORKBENCH"; sh=sc.display.shading
sp=(sh.light, sh.color_type, sh.show_cavity, sh.show_shadows)
sh.light="STUDIO"; sh.color_type="MATERIAL"; sh.show_cavity=False; sh.show_shadows=False
sc.render.resolution_x=sc.render.resolution_y=700
tgt=mathutils.Vector(TGT)
for nm,d in VIEWS:
    dv=mathutils.Vector(d).normalized(); cam.location=tgt+dv*8
    cam.rotation_euler=(-dv).to_track_quat('-Z','Y').to_euler()
    sc.render.filepath=OUTDIR+"\\"+PREFIX+nm+".png"
    bpy.ops.render.render(write_still=True)
(sc.render.engine, sc.render.resolution_x, sc.render.resolution_y, sc.render.filepath, sc.camera)=prev
(sh.light, sh.color_type, sh.show_cavity, sh.show_shadows)=sp
for n,h in hid.items():
    if n in bpy.data.objects: bpy.data.objects[n].hide_render=h
bpy.data.objects.remove(cam); bpy.data.cameras.remove(cam_d)
