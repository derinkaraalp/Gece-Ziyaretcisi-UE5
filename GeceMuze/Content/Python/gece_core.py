"""Pure game rules. World distances in centimetres, elapsed time in seconds."""
import math
from dataclasses import dataclass

TAG = "GZ_Hol_01"
START = (-250.0, 46.0, 101.0)
FOV = 96.0
REACH = 94.0
DOOR = (915.0, -421.0)
FIGURE = ("SM_Deniz", "SM_ArmL", "SM_ArmR", "SM_HipL", "SM_HipR")
BLOCKS = [
    ("Zemin", (0, 0, -17), (2250, 930, 34)),
    ("Akvaryum", (0, -350, 275), (332, 305, 550)),
]
LIGHTS = [
    ("Akvaryum", (0, -161, 260), (52, 207, 255), 1150, 585, True),
    ("Kart", (0, 6, 38), (255, 180, 75), 70, 135, False),
    ("Tavan", (-220, 67, 425), (215, 228, 255), 1800, 875, True),
    ("Personel", (915, -367, 198), (73, 241, 204), 495, 210, False),
    ("Galeri", (550, 25, 370), (165, 215, 255), 1200, 670, False),
]
for side in (-1, 1):
    BLOCKS.extend([
        ("Yan", (side*1145, 0, 260), (140, 1100, 520)),
        ("Uzun", (0, side*484, 260), (2490, 90, 520)),
        ("Serit", (side*326, -151, 48), (266, 23, 96)),
        ("Saksi", (side*743, -330, 95), (122, 123, 190)),
    ])
    for col in (231,693):
        BLOCKS.append(("Sutun",(side*col,429,210),(122,134,420)))
    for depth in (-330, 360):
        BLOCKS.append(("Kose",(side*1050,depth,150),(150,159,300)))
    for x in (-800,-310,310,800):
        LIGHTS.append(("Aplik",(x,side*358,328),(255,167,81),680,373,False))


@dataclass
class Night:
    age: float = 0.0
    phase: float = 0.0
    stride: float = 0.0
    card: bool = False
    exited: bool = False
    locked_hint: bool = False

    def step(self, dt, x, y, speed, card_xy):
        dt = min(max(dt,0),0.10)
        self.age += dt
        self.phase += min(speed,500) * dt * 0.059
        self.stride += (min(1,max(0,speed)/225)-self.stride)*min(1,dt*11)
        if not self.card and math.dist((x,y),card_xy) <= REACH:
            self.card = True
            return 'found'
        if math.dist((x,y),DOOR) < 163:
            if self.card and not self.exited:
                self.exited = True
                return 'exit'
            if not self.card and not self.locked_hint:
                self.locked_hint = True
                return 'locked'
        return None

    def angles(self):
        a = 28*self.stride * math.sin(self.phase)
        return {'SM_HipL':a,'SM_HipR':-a,'SM_ArmL':-0.70*a,'SM_ArmR':0.70*a}
