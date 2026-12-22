import json
import math
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'GeceMuze' / 'Hazir'
sys.path.insert(0, str(ROOT / 'GeceMuze' / 'Content' / 'Python'))
from gece_core import Night, START, FIGURE, BLOCKS, LIGHTS, DOOR, FOV
assets = json.loads((DATA / 'Parcalar.json').read_text())
card = assets['SM_Kart']['pivot'][:2]


class Prototype(unittest.TestCase):
    def test_plugin(self):
        descriptor=json.loads((ROOT / 'GeceMuze' / 'GeceMuze.uplugin').read_text())
        self.assertTrue(descriptor['CanContainContent'])
        self.assertIn("PythonScriptPlugin",[p['Name'] for p in descriptor['Plugins'] if p['Enabled']])
        for path in (ROOT/'GeceMuze').rglob('*.py'):
            compile(path.read_bytes(),str(path),'exec')

    def test_assets(self):
        self.assertEqual(set(assets), set(FIGURE + ("SM_Kart","SM_Hol","SM_Isik","SM_Noctiluca")))
        for name,spec in assets.items():
            self.assertTrue((DATA/(name+'.fbx')).read_bytes().startswith(b'Kaydara FBX Binary'))
            self.assertGreater(spec['faces'],0)
        self.assertTrue((DATA/'T_Gece.png').read_bytes().startswith(b'\x89PNG'))

    def test_units(self):
        height=assets['SM_HipL']['pivot'][2]
        self.assertTrue(58 <= height <= 68)
        self.assertAlmostEqual(assets['SM_HipL']['pivot'][1],-assets['SM_HipR']['pivot'][1])
        self.assertEqual(BLOCKS[0][1][2]+BLOCKS[0][2][2]/2,0)
        self.assertGreaterEqual(FOV,90)

    def test_night(self):
        game=Night()
        self.assertIsNone(game.step(.016,*START[:2],0,card))
        self.assertEqual(game.step(.016,*DOOR,0,card),'locked')
        self.assertIsNone(game.step(.016,*DOOR,0,card))
        self.assertEqual(game.step(.016,*card,0,card),'found')
        self.assertIsNone(game.step(.016,*card,0,card))
        self.assertEqual(game.step(.016,*DOOR,0,card),'exit')
        self.assertTrue(game.exited)
        self.assertIsNone(game.step(.016,*DOOR,0,card))
        self.assertFalse(Night().card)

    def test_clear_route(self):
        # Test each proxy against the template capsule with clearance, every ~3 cm.
        route=[START[:2],card,(915,6),(915,-333)]
        hero=Night()
        for point,end in zip(route,route[1:]):
            count=math.ceil(math.dist(point,end)/3)
            for i in range(count+1):
                x,y=[a+(b-a)*i/count for a,b in zip(point,end)]
                for tag,(cx,cy,_),(width,depth,_) in BLOCKS[1:]:
                    dx=max(0,abs(x-cx)-.5*width)
                    dy=max(0,abs(y-cy)-.5*depth)
                    self.assertGreater(math.hypot(dx,dy),42,tag)
                hero.step(1/60,x,y,180,card)
        self.assertTrue(hero.exited)

    def test_shadow_budget(self):
        self.assertEqual(sum(1 for row in LIGHTS if row[-1]),2)

    def test_stride(self):
        game=Night()
        for _ in range(7):
            game.step(.025,*START[:2],190,card)
        angles=game.angles()
        self.assertEqual(angles['SM_ArmL'],-angles['SM_ArmR'])
        self.assertLess(angles['SM_ArmL']*angles['SM_HipL'],0)
        for _ in range(70):
            game.step(.016,*START[:2],0,card)
        self.assertLess(max(map(abs,game.angles().values())),.01)


if __name__=="__main__":
    unittest.main()
