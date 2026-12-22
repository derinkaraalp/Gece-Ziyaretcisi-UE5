"""FBX round-trip preview of the source meshes. No Unreal runtime needed."""
from pathlib import Path
import bpy, math, json
from mathutils import Vector
root=Path(__file__).resolve().parents[1]
folder=root/'GeceMuze'/'Hazir'
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.render.engine='CYCLES'
s.cycles.samples=36
s.cycles.max_bounces=3
s.cycles.use_denoising=False
s.render.resolution_x=1120
s.render.resolution_y=630
s.render.resolution_percentage=100
s.world=bpy.data.worlds.new("Night")
s.world.color=(0.012,0.018,0.032)
s.view_settings.view_transform='AgX'
s.view_settings.look='AgX - Medium High Contrast'
tex=bpy.data.images.load(str(folder/'T_Gece.png'))
materials=[]
for emission in (.22,3.0):
 m=bpy.data.materials.new('Palette')
 m.use_nodes=True
 surface=m.node_tree.nodes.get('Principled BSDF')
 node=m.node_tree.nodes.new('ShaderNodeTexImage')
 node.image=tex
 node.interpolation='Closest'
 for key in ('Base Color','Emission Color'):
  m.node_tree.links.new(node.outputs['Color'],surface.inputs[key])
 surface.inputs['Emission Strength'].default_value=emission
 surface.inputs['Roughness'].default_value=0.68
 materials.append(m)
for name,meta in json.loads((folder/'Parcalar.json').read_text()).items():
 bpy.ops.import_scene.fbx(filepath=str(folder/(name+'.fbx')),use_anim=False)
 ob=bpy.context.selected_objects[0]
 x,y,z=meta['pivot']
 ob.location=(x/100,-y/100,z/100)
 if name not in ('SM_Hol','SM_Kart','SM_Isik','SM_Noctiluca'):
  ob.location+=Vector((-2.25,-.38,.034))
 ob.data.materials.clear()
 ob.data.materials.append(materials[int(meta['glow'])])
def light(pos,color,power,rad):
 bpy.ops.object.light_add(type='POINT',location=pos)
 obj=bpy.context.object
 obj.data.energy=power
 obj.data.color=color
 obj.data.shadow_soft_size=rad
for side in (-1,1):
 for x in (-8,-3,3,8):light((x,side*3.49,3.6),(1.,.5,.19),220,.44)
light((0,1.6,2.65),(.08,.69,1),395,1.2)
light((0,-.04,.26),(1,.56,.19),26,.16)
light((-3,-1.05,4.6),(1,.87,.72),405,1.45)
light((6,0,4.6),(.6,.75,1),340,1.5)
eye=Vector((-6.66,-2.33,2.74))
bpy.ops.object.camera_add(location=eye)
s.camera=bpy.context.object
s.camera.data.lens=18
s.camera.rotation_euler=(Vector((-2.,.33,1.86))-eye).to_track_quat('-Z','Y').to_euler()
s.render.filepath=str(root/'Hol-Blender.png')
bpy.ops.render.render(write_still=True)
