"""A 9:16 Roblox mystery short authored for the supplied Remotion engine."""
from shorts.scene import OFF, close_up, cover, kf, medium, shot, wide


TITLE = "THE SHADOW THAT RAN"

BEATS = [
    {"id": "b1", "text": "In this town, your shadow disappears one hour before you do.", "pause": 0.08},
    {"id": "b2", "text": "When it runs away, a little countdown appears above your head.", "pause": 0.08},
    {"id": "b3", "text": "Yesterday, mine sprinted across the playground while I stood perfectly still.", "pause": 0.08},
    {"id": "b4", "text": "I chased it, and my little sister Tavi hurried after me.", "pause": 0.08},
    {"id": "b5", "text": "Her shadow stopped at the school gate and pointed inside.", "pause": 0.08},
    {"id": "b6", "text": "The hallway clock showed fifty-nine minutes, counting down in red.", "pause": 0.08},
    {"id": "b7", "text": "Then Tavi's shadow vanished right beside the old lockers.", "pause": 0.08},
    {"id": "b8", "text": "Every kid ran away; I squeezed her hand and stayed.", "pause": 0.08},
    {"id": "b9", "text": "A dark doorway flickered behind Room 101, whispering Tavi's name from inside.", "pause": 0.18},
    {"id": "w1", "text": "TAVI!", "voice": "am_michael", "shout": True, "pause": 0.12},
    {"id": "w2", "text": "GRAB!", "voice": "am_michael", "shout": True, "pause": 0.12},
    {"id": "w3", "text": "MY!", "voice": "am_michael", "shout": True, "pause": 0.12},
    {"id": "w4", "text": "HAND!", "voice": "am_michael", "shout": True, "pause": 0.12},
    {"id": "b10", "text": "The lights burst, and Tavi tumbled into my arms, still clutching my sleeve.", "pause": 0.12},
    {"id": "b11", "text": "Her shadow snapped beneath her shoes, trembling just as hard as we were.", "pause": 0.08},
    {"id": "b12", "text": "Everyone cheered, until mine pointed home and sprinted faster than I could follow.", "pause": 0.28},
]

# Leave music empty until a track with verified reuse rights is supplied.
MUSIC = None
SFX = [
    ("b1", "whoosh"),
    ("b2", "pop", {"vol": 0.65}),
    ("b3", "swish"),
    ("b5", "ding_dong", {"vol": 0.5}),
    ("b6", "bell_low", {"vol": 0.45}),
    ("b7", "sad", {"vol": 0.5}),
    ("b9", "riser", {"dur": 1.0, "vol": 0.7}),
    ("w1", "impact", {"vol": 0.65}),
    ("w2", "impact", {"vol": 0.65}),
    ("w3", "impact", {"vol": 0.65}),
    ("w4", "reveal", {"vol": 0.65}),
    ("b10", "thud", {"vol": 0.55}),
    ("b11", "sparkle", {"vol": 0.45}),
    ("b12", "twist", {"vol": 0.65}),
]

CAST = {
    "hero": {
        "extends": "kid_boy",
        "hair": {"style": "messyFringe", "color": "darkBrown"},
        "top": {"style": "hoodie", "color": "blue", "secondary": "white"},
        "bottom": {"style": "jeans", "color": "denim"},
        "accessories": ["headphones"],
    },
    "tavi": {
        "extends": "kid_girl",
        "hair": {"style": "pigtails", "color": "goldenBlonde"},
        "top": {"style": "dress", "color": "pink"},
        "scale": 0.75,
    },
    "hero_shadow": {
        "extends": "kid_boy",
        "hair": {"style": "messyFringe", "color": "black"},
        "top": {"style": "hoodie", "color": "charcoal", "secondary": "black"},
        "bottom": {"style": "jeans", "color": "black"},
        "shoes": {"style": "sneakers", "color": "black", "sole": "black"},
    },
}


HERO_PLAYGROUND = [-4.5, 0, 0.5]
TAVI_PLAYGROUND = [4.5, 0, 0.5]
HERO_HALLWAY = [-4.5, 0, 1]
TAVI_HALLWAY = [4.5, 0, 1]


def _cuts(a, b, center=(0, 0, 0), hero_pos=HERO_HALLWAY, tavi_pos=TAVI_HALLWAY, climax=False):
    shake = 0.06 if climax else None
    return cover(
        a,
        b,
        [
            lambda x, y: wide(x, y, center=center, dist=21),
            lambda x, y: medium(x, y, center=center, dist=14),
            lambda x, y: close_up(x, y, hero_pos, dist=8, side=-0.7, shake=shake),
            lambda x, y: close_up(x, y, tavi_pos, scale=0.75, dist=8, side=0.7, shake=shake),
        ],
        target_sec=2.5,
    )


def scenes(T):
    # Boundaries land one frame before each new spoken beat.
    overview_end = T.B["b3"] - 1
    playground_end = T.B["b5"] - 1
    gate_end = T.B["b6"] - 1
    hallway_end = T.B["w1"] - 1
    shout_end = T.B["b10"] - 1
    end = T.END

    return [
        {
            "id": "town_hook",
            "location": "town_overview",
            "startFrame": 0,
            "endFrame": overview_end,
            "cameraShots": cover(
                0,
                overview_end,
                [
                    lambda a, b: shot(a, b, [-10, 62, 74], [-2, 46, 56], [8, 0, -6], [6, 2, -8], 55),
                    lambda a, b: shot(a, b, [-3, 38, 50], [0, 22, 28], [4, 0, 0], [0, 0, 0], 52),
                ],
                target_sec=2.5,
            ),
            "characters": {},
        },
        {
            "id": "playground_chase",
            "location": "playground",
            "startFrame": overview_end,
            "endFrame": playground_end,
            "cameraShots": _cuts(overview_end, playground_end, center=(0, 0, 0), hero_pos=HERO_PLAYGROUND, tavi_pos=TAVI_PLAYGROUND),
            "characters": {
                "hero": [
                    kf(overview_end, HERO_PLAYGROUND, 0, "idle", "shocked"),
                    kf(T.B["b3"], HERO_PLAYGROUND, 0, "sprint", "panic", "creepy_shadow"),
                    kf(T.B["b4"], [-3.5, 0, 0.5], 0, "sprint", "panic", "creepy_shadow"),
                    kf(playground_end, [-3.5, 0, 0.5], 0, "point", "shocked", "creepy_shadow"),
                ],
                "tavi": [
                    kf(overview_end, OFF, 0, "idle", "sleeping"),
                    kf(T.B["b4"], TAVI_PLAYGROUND, -0.3, "sprint", "happy"),
                    kf(playground_end, TAVI_PLAYGROUND, -0.3, "point", "shocked"),
                ],
            },
        },
        {
            "id": "school_gate",
            "location": "school_exterior",
            "schoolName": "Maple Ridge School",
            "startFrame": playground_end,
            "endFrame": gate_end,
            "cameraShots": _cuts(playground_end, gate_end, center=(0, 0, 0), hero_pos=HERO_PLAYGROUND, tavi_pos=TAVI_PLAYGROUND),
            "characters": {
                "hero": [
                    kf(playground_end, HERO_PLAYGROUND, 0, "walk", "worried"),
                    kf(gate_end, HERO_PLAYGROUND, 0, "point", "shocked"),
                ],
                "tavi": [
                    kf(playground_end, TAVI_PLAYGROUND, 0.3, "walk", "worried"),
                    kf(gate_end, TAVI_PLAYGROUND, 0.3, "point", "shocked", "creepy_shadow"),
                ],
            },
        },
        {
            "id": "hallway_countdown",
            "location": "hallway",
            "isNight": True,
            "startFrame": gate_end,
            "endFrame": hallway_end,
            "cameraShots": _cuts(gate_end, hallway_end),
            "characters": {
                "hero": [
                    kf(gate_end, HERO_HALLWAY, 0, "walk", "worried"),
                    kf(T.B["b7"], [-3.5, 0, 1], -0.2, "reach", "panic"),
                    kf(hallway_end, [-3.5, 0, 1], -0.2, "point", "shocked"),
                ],
                "tavi": [
                    kf(gate_end, TAVI_HALLWAY, 0, "walk", "worried", "creepy_shadow"),
                    kf(T.B["b7"], TAVI_HALLWAY, 0, "knocked", "panic"),
                    kf(hallway_end, TAVI_HALLWAY, 0, "idle", "panic"),
                ],
            },
        },
        {
            "id": "room_101_rescue",
            "location": "hallway",
            "isNight": True,
            "startFrame": hallway_end,
            "endFrame": shout_end,
            "cameraShots": _cuts(hallway_end, shout_end, climax=True),
            "characters": {
                "hero": [
                    kf(hallway_end, HERO_HALLWAY, 0, "reach", "panic"),
                    kf(shout_end, HERO_HALLWAY, 0, "point", "angry", "pointer"),
                ],
                "tavi": [
                    kf(hallway_end, OFF, 0, "idle", "sleeping"),
                    kf(shout_end, OFF, 0, "idle", "panic"),
                ],
            },
        },
        {
            "id": "shadow_twist",
            "location": "hallway",
            "startFrame": shout_end,
            "endFrame": end,
            "cameraShots": _cuts(shout_end, end, center=(0, 0, -2), hero_pos=HERO_HALLWAY, tavi_pos=TAVI_HALLWAY),
            "characters": {
                "hero": [
                    kf(shout_end, HERO_HALLWAY, 0, "reach", "shocked"),
                    kf(T.B["b11"], HERO_HALLWAY, 0.5, "celebrate", "happy"),
                    kf(T.B["b12"], HERO_HALLWAY, 0.5, "idle", "shocked"),
                    kf(end, HERO_HALLWAY, 0.5, "idle", "shocked"),
                ],
                "tavi": [
                    kf(shout_end, OFF, 0, "idle", "sleeping"),
                    kf(T.B["b10"], TAVI_HALLWAY, -0.3, "knocked", "shocked"),
                    kf(T.B["b11"], TAVI_HALLWAY, -0.3, "celebrate", "happy"),
                    kf(T.B["b12"], TAVI_HALLWAY, -0.3, "celebrate", "happy"),
                    kf(end, TAVI_HALLWAY, -0.3, "celebrate", "happy"),
                ],
                "hero_shadow": [
                    kf(shout_end, OFF, 0, "idle", "deadpan"),
                    kf(T.B["b12"], [0, 0, -3], 0, "point", "deadpan"),
                    kf(end, [0, 0, -8], 0, "sprint", "deadpan"),
                ],
            },
        },
    ]

