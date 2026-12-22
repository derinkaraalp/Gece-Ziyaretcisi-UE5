"""Build a new map in a fresh UE5 Third Person (Blueprint, None) project."""
import json
from pathlib import Path
import unreal as u
from gece_core import START, FOV, TAG, BLOCKS, LIGHTS, FIGURE

SRC = Path(__file__).resolve().parents[2] / "Hazir"
SPEC = json.loads((SRC / "Parcalar.json").read_text(encoding="utf8"))
ASSET = u.EditorAssetLibrary
ROOT = "/Game/Gece01"
LEVEL = ROOT + "/L_MuzeHolu"
V = u.Vector
R = u.Rotator


def message(question):
    return u.EditorDialog.show_message("Gece Ziyaretçisi", question, u.AppMsgType.YES_NO) == u.AppReturnType.YES


def blueprint():
    name = "/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter"
    if not ASSET.does_asset_exist(name):
        candidates = [p.split(".")[0] for p in ASSET.list_assets("/Game", recursive=True)
                      if p.split(".")[0].endswith("/BP_ThirdPersonCharacter")]
        if len(candidates) != 1:
            raise RuntimeError("BP_ThirdPersonCharacter bulunamadı. Games > Third Person > Blueprint, Variant None ile temiz bir proje aç.")
        name = candidates[0]
    cls = ASSET.load_blueprint_class(name)
    if not cls:
        raise RuntimeError("Third Person karakter sınıfı yüklenemedi.")
    return cls


def import_assets():
    tools = u.AssetToolsHelpers.get_asset_tools()
    result = {}
    for name in ["T_Gece"] + list(SPEC):
        mesh = name.startswith("SM_")
        folder = ROOT+"/Kaynak/"+name
        typ = u.StaticMesh if mesh else u.Texture2D
        # A dedicated directory also handles the Interchange importer's auto-naming.
        def existing():
            if not ASSET.does_directory_exist(folder):
                return []
            return [obj for obj in (ASSET.load_asset(p) for p in ASSET.list_assets(folder))
                    if isinstance(obj, typ)]
        objects = existing()
        if not objects:
            task = u.AssetImportTask()
            source = SRC / (name + (".fbx" if mesh else ".png"))
            for key,value in {"filename":str(source), "destination_path":folder,
                              "destination_name":name, "automated":True,
                              "replace_existing":False, "save":True}.items():
                task.set_editor_property(key,value)
            if mesh:
                opts = u.FbxImportUI()
                opts.set_editor_property("automated_import_should_detect_type",False)
                opts.set_editor_property("mesh_type_to_import",u.FBXImportType.FBXIT_STATIC_MESH)
                for key in ["import_as_skeletal","import_materials","import_textures","import_animations"]:
                    opts.set_editor_property(key,False)
                opts.set_editor_property("import_mesh",True)
                data = opts.get_editor_property("static_mesh_import_data")
                for key,val in {"combine_meshes":True,"auto_generate_collision":False,
                                "convert_scene":True,"force_front_x_axis":False,
                                "generate_lightmap_u_vs":False}.items():
                    try:
                        data.set_editor_property(key,val)
                    except Exception as e:
                        u.log_warning(str(e))
                task.set_editor_property("options",opts)
            tools.import_asset_tasks([task])
            objects = [obj for obj in task.get_objects() if isinstance(obj,typ)] or existing()
        if len(objects)!=1:
            raise RuntimeError(name+" için tek bir içe aktarılmış varlık bekleniyordu. Output Log'u kontrol et.")
        result[name] = objects[0]
    return result


def material(name, texture, multiplier):
    path = ROOT + "/" + name
    if ASSET.does_asset_exist(path):
        return ASSET.load_asset(path)
    tools = u.AssetToolsHelpers.get_asset_tools()
    lib = u.MaterialEditingLibrary
    mat = tools.create_asset(name,ROOT,u.Material,u.MaterialFactoryNew())
    mat.set_editor_property('two_sided',True)
    sample = lib.create_material_expression(mat,u.MaterialExpressionTextureSample,-650,-120)
    sample.set_editor_property("texture",texture)
    bright = lib.create_material_expression(mat,u.MaterialExpressionMultiply,-275,170)
    bright.set_editor_property('const_b',multiplier)
    # Empty output names use the first pin even when UE changes the RGB caption.
    if not all([lib.connect_material_property(sample,"",u.MaterialProperty.MP_BASE_COLOR),
                lib.connect_material_expressions(sample,"",bright,"A"),
                lib.connect_material_property(bright,"",u.MaterialProperty.MP_EMISSIVE_COLOR)]):
        raise RuntimeError("Renk bağlantısı oluşturulamadı. "+name)
    lib.recompile_material(mat)
    ASSET.save_loaded_asset(mat)
    return mat


def spawn(cls, label, point, tag=None):
    actor = u.get_editor_subsystem(u.EditorActorSubsystem).spawn_actor_from_class(cls,V(*point),R())
    if not actor:
        raise RuntimeError(label+" oluşturulamadı.")
    actor.set_actor_label(label)
    if tag:
        actor.set_editor_property("tags",[u.Name(TAG),u.Name("GZ_"+tag)])
    return actor


def fixture(name, point, tint, intensity, radius, shadow):
    lamp = spawn(u.PointLight,"Işık • "+name,point,"Lamba_"+name if name=="Kart" else None)
    component = lamp.get_component_by_class(u.PointLightComponent)
    component.set_mobility(u.ComponentMobility.MOVABLE)
    component.set_editor_property("attenuation_radius",float(radius))
    component.set_editor_property("cast_shadows",shadow)
    component.set_editor_property("source_radius",14.0)
    try:
        component.set_editor_property("intensity_units", u.LightUnits.LUMENS)
    except Exception as exc:
        u.log_warning(str(exc))
    component.set_light_color(u.LinearColor(*[(v/255.0)**2.2 for v in tint],1.0))
    component.set_intensity(float(intensity))


def bumpers():
    cube = u.load_asset('/Engine/BasicShapes/Cube.Cube')
    if not cube:
        raise RuntimeError("Unreal temel küpü bulunamadı.")
    for i,(name,point,size) in enumerate(BLOCKS):
        a = spawn(u.StaticMeshActor,"Sınır %02d • %s"%(i,name),point)
        comp = a.get_component_by_class(u.StaticMeshComponent)
        comp.set_static_mesh(cube)
        a.set_actor_scale3d(V(*[v/100.0 for v in size]))
        comp.set_collision_profile_name('BlockAll')
        comp.set_editor_property("cast_shadow",False)
        comp.set_visibility(False)
        a.set_actor_hidden_in_game(True)


def build_map(klass, assets, mats):
    def prop(name, point):
        ob = spawn(u.StaticMeshActor,name,point,name)
        comp = ob.get_component_by_class(u.StaticMeshComponent)
        comp.set_mobility(u.ComponentMobility.MOVABLE)
        comp.set_static_mesh(assets[name])
        comp.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
        comp.set_material(0,mats[bool(SPEC[name]["glow"])])
        if SPEC[name]["glow"]:
            comp.set_editor_property("cast_shadow",False)
        return ob

    for key in ("SM_Hol","SM_Isik","SM_Kart","SM_Noctiluca"):
        prop(key, SPEC[key]["pivot"])
    bumpers()
    for entry in LIGHTS:
        fixture(*entry)
    hero = spawn(klass,"Deniz • Third Person",START,"Oyuncu")
    hero.set_editor_property("auto_possess_player",u.AutoReceiveInput.PLAYER0)
    body = hero.get_component_by_class(u.SkeletalMeshComponent)
    camera = hero.get_component_by_class(u.CameraComponent)
    arm = hero.get_component_by_class(u.SpringArmComponent)
    if not all([body,camera,arm]):
        raise RuntimeError("Standart Third Person bileşenleri bulunamadı.")
    body.set_visibility(False)
    body.set_hidden_in_game(True)
    camera.set_field_of_view(FOV)
    arm.set_editor_property("target_arm_length",455.0)
    arm.set_editor_property("socket_offset",V(0,48,53))
    move = hero.get_component_by_class(u.CharacterMovementComponent)
    move.set_editor_property("max_walk_speed",343.0)
    capsule = hero.get_component_by_class(u.CapsuleComponent)
    feet = hero.get_actor_location()
    feet.z -= capsule.get_scaled_capsule_half_height()
    keep = u.AttachmentRule.KEEP_WORLD
    for name in FIGURE:
        pos = V(*SPEC[name]["pivot"])+feet
        part = prop(name,(pos.x,pos.y,pos.z))
        part.attach_to_actor(hero,u.Name('None'),keep,keep,keep,False)
        if part.get_attach_parent_actor()!=hero:
            raise RuntimeError("Deniz parçası karaktere bağlanamadı. "+name)
    # Keep a known safe start if the template respawns after the pawn is destroyed.
    spawn(u.PlayerStart,"Yedek başlangıç",(-445,35,112))
    editor = u.get_editor_subsystem(u.UnrealEditorSubsystem)
    try:
        editor.set_level_viewport_camera_info(V(-665,207,258),R(pitch=-11,yaw=-22))
    except Exception as exc:
        u.log_warning(str(exc))


def setup():
    levels = u.get_editor_subsystem(u.LevelEditorSubsystem)
    if u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world():
        raise RuntimeError("Önce Play oturumunu durdur.")
    if u.EditorLoadingAndSavingUtils.get_dirty_map_packages():
        raise RuntimeError("Açık projedeki bekleyen değişiklikleri kaydet veya geri al. Sonra kurulumu tekrar çalıştır.")
    if ASSET.does_asset_exist(LEVEL):
        if message("L_MuzeHolu zaten var. Kayıtlı haritayı açmak ister misin?"):
            levels.load_level(LEVEL)
        return
    klass = blueprint()
    if not message("Yeni müze haritası Content/Gece01 altında oluşturulacak. Açık harita değişecek. Devam edilsin mi?"):
        return
    assets = import_assets()
    mats = [material("M_Gece",assets["T_Gece"],0.22),material("M_Parlak",assets["T_Gece"],3.0)]
    if not levels.new_level(LEVEL):
        raise RuntimeError("Yeni harita oluşturulamadı. Gece01 klasörünü kontrol et.")
    try:
        build_map(klass, assets, mats)
    except Exception:
        u.log_error("Kurulum yarım kaldı. Haritayı kaydetmeden kapat ve README içindeki kurtarma adımlarına bak.")
        raise
    if not levels.save_current_level():
        raise RuntimeError("Harita kaydedilemedi. Output Log'u kontrol et.")
    u.EditorDialog.show_message("Gece Ziyaretçisi","Hol hazır. Play > Selected Viewport ile başlat. Kartı alıp personel kapısına ilerle.",u.AppMsgType.OK)
