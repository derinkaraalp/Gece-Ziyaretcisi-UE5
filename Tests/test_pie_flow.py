"""Small test double for event routing, not an Unreal editor integration test."""
from pathlib import Path
import sys
import unittest
from unittest.mock import patch
from types import SimpleNamespace as N

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"GeceMuze"/"Content"/"Python"))
from gece_core import TAG, DOOR, FIGURE


class Actor:
    def __init__(self, name):
        self.name = name
        self.point = N(x=0.0, y=6.0, z=4.0)
        self.hidden = False
        self.pitch = None

    def get_editor_property(self, key):
        assert key == "tags"
        return [TAG, 'GZ_'+self.name]

    def get_actor_location(self):
        return self.point

    def get_velocity(self):
        return N(x=110, y=0)

    def set_actor_hidden_in_game(self, value):
        self.hidden = value

    def set_actor_relative_rotation(self, rotator, sweep, teleport):
        self.pitch = rotator.pitch

    def set_actor_location(self, point, sweep, teleport):
        self.point = point


class Playback(unittest.TestCase):
    def test_stepping_and_restart(self):
        objects = {key:Actor(key) for key in (*FIGURE,'SM_Noctiluca','Oyuncu','Lamba_Kart','SM_Kart')}
        player = objects['Oyuncu']
        player.point.x = -245
        messages, callbacks = [], []
        current = N(world=object(), paused=False)
        fake = N(
            get_editor_subsystem=lambda cls:N(get_game_world=lambda:current.world),
            UnrealEditorSubsystem=object,
            GameplayStatics=N(is_game_paused=lambda world:current.paused,
                get_all_actors_with_tag=lambda world,tag:objects.values(),
                get_player_pawn=lambda world,index:player),
            register_slate_post_tick_callback=lambda fn:callbacks.append(fn) or 42,
            SystemLibrary=N(print_string=lambda world,text,**kw:messages.append(text)),
            Rotator=N, LinearColor=lambda *args:args,log_error=self.fail)
        with patch.dict(sys.modules,unreal=fake):
            import gece_pie
            gece_pie.register()
            gece_pie.register()
            self.assertEqual(len(callbacks),1)
            step=callbacks[0]
            step(.016)
            self.assertEqual(len(messages),1)
            self.assertNotEqual(objects['SM_HipL'].pitch,0)
            current.paused=True
            player.point.x=0
            step(.016)
            self.assertFalse(objects['SM_Kart'].hidden)
            current.paused=False
            step(.016)
            self.assertTrue(objects['SM_Kart'].hidden)
            self.assertTrue(objects['Lamba_Kart'].hidden)
            player.point.x,player.point.y=DOOR
            step(.016)
            self.assertIn('Deneme sonu',messages[-1])
            current.world=None
            step(.016)
            self.assertIsNone(gece_pie._current)
