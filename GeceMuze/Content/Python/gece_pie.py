"""Editor preview only. Never touch actors in an edit world or in another level."""
import math
import unreal as ue
from gece_core import Night, TAG

_current = None
_tick_handle = None
_failed = False


def note(world, message):
    ue.SystemLibrary.print_string(world, message, print_to_screen=True,
        print_to_log=True, text_color=ue.LinearColor(1, .77, .32, 1), duration=6.0)


def update(delta):
    global _current, _failed
    subsystem = ue.get_editor_subsystem(ue.UnrealEditorSubsystem)
    world = subsystem.get_game_world() if subsystem else None
    if not world:
        _current = None
        _failed = False
        return
    if _failed or ue.GameplayStatics.is_game_paused(world):
        return
    if _current is None and not ue.GameplayStatics.get_player_pawn(world,0):
        return
    try:
        if _current is None or _current[0] != world:
            items = ue.GameplayStatics.get_all_actors_with_tag(world, TAG)
            actors = {}
            for actor in items:
                for tag in actor.get_editor_property("tags"):
                    if str(tag).startswith('GZ_'):
                        actors[str(tag)[3:]] = actor
            if "SM_Kart" not in actors:
                _current = (world, None, {}, None)
                return
            p = actors['SM_Kart'].get_actor_location()
            _current = world, Night(), actors, (p.x, p.y)
            note(world, "Deniz   /   Yerde bir kart var. Yanına kadar git.")
        _, state, actors, card = _current
        if state is None:
            return
        hero = actors.get('Oyuncu')
        if not hero or ue.GameplayStatics.get_player_pawn(world,0) != hero:
            return
        pos = hero.get_actor_location()
        v = hero.get_velocity()
        event = state.step(delta, pos.x, pos.y, math.hypot(v.x,v.y),card)
        if event == 'found':
            actors["SM_Kart"].set_actor_hidden_in_game(True)
            if 'Lamba_Kart' in actors:
                actors['Lamba_Kart'].set_actor_hidden_in_game(True)
            note(world, "Merak   /   Dr. Suna’nın kartı. Turkuaz ışıklı kapıya götür.")
        elif event == 'locked':
            note(world, "Deniz   /   Kilitli. Holde düşen kartı bulmalıyım.")
        elif event == 'exit':
            note(world, "01   /   Kilit açıldı. İçeriden iki tık sesi geldi…   •   Deneme sonu")
        for name, angle in state.angles().items():
            actors[name].set_actor_relative_rotation(ue.Rotator(pitch=angle),False,True)
        jelly = actors["SM_Noctiluca"]
        point = jelly.get_actor_location()
        point.z = 344 + math.sin(state.age*1.45)*12
        jelly.set_actor_location(point,False,True)
    except Exception:
        import traceback
        _failed = True
        ue.log_error("Gece PIE\n"+traceback.format_exc())


def register():
    global _tick_handle
    if _tick_handle is None:
        _tick_handle = ue.register_slate_post_tick_callback(update)
