"""Blender 4.3, run with --background --python-exit-code 1 --python Tools/export_ue.py -- MODEL_DIR."""
import bpy
import math, sys, json, struct, zlib
from pathlib import Path
from mathutils import Vector, Matrix
from collections import defaultdict

src = Path(sys.argv[sys.argv.index('--')+1]).resolve()
out = Path(__file__).resolve().parents[1] / 'GeceMuze' / 'Hazir'
out.mkdir(exist_ok=True, parents=True)
palette, spec = {}, {}
grid, tile = 16, 32

def srgb(v):
    s = v*12.92 if v<0.0031308 else 1.055*v**(1/2.4)-0.055
    return min(255,max(0,round(s*255)))

def uv(c,k):
    key = tuple(srgb(x) for x in c[:3])
    i=palette.setdefault(key,len(palette))
    assert i < grid*grid
    u,v = ((.26,.26),(.74,.26),(.74,.74),(.26,.74))[k%4]
    return ((i%grid+u)/grid,1-(i//grid+v)/grid)

def write_png():
    def number(n):return struct.pack('>I',n)
    def block(kind,b):return number(len(b))+kind+b+number(zlib.crc32(kind+b))
    rows = list(palette.keys())+[(12,18,26)]*(grid**2-len(palette))
    data=b''.join((b'\0'+b''.join(bytes(px)*tile for px in rows[i:i+grid]))*tile for i in range(0,len(rows),grid))
    (out/'T_Gece.png').write_bytes(b'\x89PNG\r\n\x1a\n'+block(b'IHDR',number(grid*tile)*2+bytes([8,2,0,0,0]))+block(b'IDAT',zlib.compress(data,9))+block(b'IEND',b''))

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system='METRIC'
    bpy.context.scene.unit_settings.scale_length=1.0

def export(name, sources, transform, pivot, glow):
    vertices,triangles,coords=[],[],[]
    for o in sources:
        m=o.data
        start=len(vertices)
        vertices.extend([transform @ (o.matrix_world @ v.co)-pivot for v in m.vertices])
        colors=m.color_attributes.active_color
        base=m.materials[0].diffuse_color
        for f in m.polygons:
            triangles.append(tuple(start+i for i in f.vertices))
            for j,k in enumerate(f.loop_indices):
                col=colors.data[k if colors.domain=='CORNER' else m.loops[k].vertex_index].color if colors else base
                coords.append(uv(col,j))
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(vertices,[],triangles)
    mesh.update()
    # Declare slot 0 explicitly for both the legacy and Interchange FBX importers.
    mesh.materials.append(bpy.data.materials.get("M_GZ_Slot") or bpy.data.materials.new("M_GZ_Slot"))
    assert len(mesh.loops)==len(coords)
    layer=mesh.uv_layers.new(name='UVMap')
    layer.data.foreach_set('uv',[val for p in coords for val in p])
    actor=bpy.data.objects.new(name,mesh)
    bpy.context.scene.collection.objects.link(actor)
    bpy.ops.object.select_all(action='DESELECT')
    actor.select_set(True)
    bpy.context.view_layer.objects.active=actor
    bpy.context.view_layer.update()
    result=bpy.ops.export_scene.fbx(filepath=str(out/(name+'.fbx')),use_selection=True,
        object_types={'MESH'},apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',
        use_mesh_modifiers=False,axis_forward='-Y',axis_up='Z',bake_anim=False,
        use_custom_props=False,mesh_smooth_type='FACE',path_mode='STRIP')
    assert 'FINISHED' in result
    spec[name]={'pivot':[round(v*100,3) for v in (pivot.x,-pivot.y,pivot.z)],
                'size':[round(v*100,3) for v in actor.dimensions],
                'faces':len(triangles),'glow':glow}
    bpy.data.objects.remove(actor,do_unlink=True)

for model in ('hol','deniz'):
    reset()
    bpy.ops.import_scene.gltf(filepath=str(src/(model+'.glb')))
    parts=defaultdict(list)
    if model=='deniz':
        # Reset the source snapshot to a neutral pose, keeping the original pivots.
        for n in ('Head','Torso','HipL','HipR','KneeL','KneeR','FootL','FootR','ArmL','ArmR','ElbowL','ElbowR'):
            o=bpy.data.objects[n]
            o.rotation_mode='XYZ'
            o.rotation_euler=(0,0,0)
        for n in ('HipL','HipR','Torso'):
            bpy.data.objects[n].location.z=.621
        for n in ('ArmL','ArmR'):
            bpy.data.objects[n].rotation_euler.y=.15 if n.endswith('L') else -.15
        bpy.context.view_layer.update()
    for obj in bpy.context.scene.objects:
        if obj.type!='MESH':continue
        mat_id=int(obj.data.materials[0].name.split('_')[-1])
        if model=='hol':
            # Alpha decals and billboard glows are replaced with local lights.
            if 17<=mat_id<=22:group='Kart'
            elif mat_id in (48,50,61):group='Hol'
            elif mat_id in (49,62):group='Isik'
            elif mat_id in (0,1,3) or 4<=mat_id<=16:group='Noctiluca'
            else:continue
        else:
            if mat_id==7:continue
            group='Deniz'
            ancestor=obj.parent
            while ancestor:
                if ancestor.name in ['ArmL','ArmR','HipL','HipR']:
                    group=ancestor.name
                    break
                ancestor=ancestor.parent
        parts[group].append(obj)
    for group,objects in parts.items():
        mat=Matrix.Rotation(math.pi/2,3,'Z') if model=='deniz' else Matrix.Identity(3)
        pivot=Vector((0,0,0))
        if group in ['ArmL','ArmR','HipL','HipR']:
            pivot=mat@bpy.data.objects[group].matrix_world.translation
        elif group=='Kart':pivot=bpy.data.objects['Card'].matrix_world.translation
        elif group=='Noctiluca':pivot=bpy.data.objects[group].matrix_world.translation
        export('SM_'+group,objects,mat,pivot,group in ('Noctiluca','Isik'))
write_png()
assert len(spec)==9
for n,d in spec.items():
    reset()
    bpy.ops.import_scene.fbx(filepath=str(out/(n+'.fbx')),use_anim=False)
    obj,=[o for o in bpy.context.scene.objects if o.type=='MESH']
    dims=[float(x*100) for x in obj.dimensions]
    assert all(abs(x-y)<.08 for x,y in zip(dims,d['size'])),(n,dims,d)
    assert len(obj.data.polygons)==d['faces'] and len(obj.data.uv_layers)==1 and len(obj.data.materials)==1
(out/'Parcalar.json').write_text(json.dumps(spec,indent=2)+'\n')
print('FBX VALID',len(spec),len(palette),sum(i['faces'] for i in spec.values()))
