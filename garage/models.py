"""The garage: turn downloaded car models into one compact vertex format for the film renderer.

Surface kinds understood by scene.frag:
1 matte / textured   2 body paint chosen per car   3 dark glass   4 red lens
5 polished metal     6 lamp   8 glossy paint in its own colour   9 textured alloy
Richer versions used from the 1998 film on:
14 clear-coat paint   15 smoked glass   16 covered lamp   17 alloy   18 printed sign
19 clear-coat paint shaded by a texture, in a colour chosen per car   20 fur that swings in the wind
21 a picture seen through tinted glass   22 red lamp sign, 23 blue light: only while the alarm is on
"""
import io
import sys

import bpy
import numpy as np
from PIL import Image, ImageDraw, ImageFont

BLACK = (.045, .05, .06)
RUBBER = (.075, .08, .09)

files = {'ferrari': '1999_ferrari_360_modena.glb', 'veyron': 'bugatti_veyron.glb',
         'passat': '2000_volkswagen_passat_variant_b5_fl_lpmp.glb', 'bmw': '2005_bmw_m3_e46.glb',
         'audi': 'audi.glb', 'porsche': 'porsche.glb', 'golf': 'golf.glb', 'holiday': 'holiday.glb', 'undercover': 'undercover.glb', 'oma': 'undercover.glb', 'hilti': 'undercover.glb', 'turbo': 'turbo.glb', 'slr': 'slr.glb',
         'm3': 'm3.glb', 'lamborghini': 'lamborghini.glb', 'f430': 'f430.glb', 'carreragt': 'carreragt.glb'}
lengths = {'ferrari': 4.477, 'veyron': 4.462, 'passat': 4.682, 'bmw': 4.492,
           'audi': 4.483, 'porsche': 4.430, 'golf': 4.149, 'holiday': 4.682, 'undercover': 4.682, 'oma': 4.682, 'hilti': 4.682, 'turbo': 4.435, 'slr': 4.656, 'm3': 4.492, 'lamborghini': 4.580, 'f430': 4.512, 'carreragt': 4.613}


# Each rule returns (kind, colour, use texture, spins with the wheel) or None to leave the part out.
def ferrari(obj, mat, key):
    if 'INTERIOR' in obj or '_INT_' in obj and not ('MIRROR' in obj or 'DOOR' in obj and 'ext' in obj):
        return None
    return {'tire': (1, RUBBER, True, True), 'material_10': (9, None, True, True),
            'rotor': (1, None, True, True), 'misc': (1, None, True, False),
            'material_13': (8, None, True, False), 'badges': (1, None, True, False),
            'lights': (6, None, True, False), 'Light_Emiss': (6, None, True, False),
            'Light_glass_Color': (6, None, True, False), 'glas_surr': (1, BLACK, False, False),
            'winsows': (3, BLACK, False, False), 'chassis': (1, BLACK, False, False)}.get(mat)


def veyron(obj, mat, key):
    part = int(obj.split('_')[1])
    if part in (2, 3, 9, 15, 16, 17, 18, 19, 20) and key != (610, 610, 610):
        return None
    if part in (21, 22, 23, 24):
        return 1, None, True, False
    if part == 4 or part == 5 and key[0] == 202:
        return 1, RUBBER, False, True
    if part == 5 and key[0] == 91:
        return 1, (.2, .21, .23), False, True
    if part == 13:
        return 9, (.66, .68, .71), False, True
    if part == 14:
        return 1, (.38, .39, .41), False, True
    if part == 10:
        return 8, (.33, .55, .83), False, False
    if part == 12:
        return 8, (.035, .055, .125), False, False
    if part == 5 or part == 11 or part == 7 and key[0] == 468:
        return 5, (.6, .62, .65), False, False
    if part == 15:
        return 6, (.9, .9, .92), False, False
    if part == 8:
        return 9, (.42, .45, .5), False, False
    return {191: (3, BLACK, False, False) if key[1] == 209 else (1, BLACK, False, False),
            376: (4, BLACK, False, False), 571: (4, BLACK, False, False), 533: None,
            610: None,
            738: (5, (.8, .8, .82), False, True)}.get(key[0], (1, BLACK, False, False))


def passat(obj, mat, key):
    if obj in ('Object_46', 'Object_51'):
        return None                       # steered front wheels, replaced below
    return {'Paint': (2, BLACK, False, False), 'Body': (1, None, True, False),
            'Glass': (3, BLACK, False, False), 'Wheel': (1, None, True, True),
            'Plate.001': (1, None, True, False), 'Black_plastic': (1, BLACK, False, False),
            'Red_lights': (4, BLACK, False, False), 'Light_wht': (6, (.86, .9, .94), False, False),
            'Light_orange': (6, (.95, .5, .08), False, False)}.get(mat)


def bmw(obj, mat, key):
    return {'cromo': (5, (.6, .62, .65), False, False), 'parrilla': (1, None, True, False),
            'bajo': (1, BLACK, False, False), 'llanta': (1, RUBBER, False, True),
            'M305': (2, BLACK, False, False), 'M305_plast': (1, None, True, False),
            'M305_luz': (6, None, True, False), 'M305_rin': (9, None, True, True),
            'M305_luz2': (4, BLACK, False, False), 'nglass': (3, BLACK, False, False),
            'vidrios': (3, BLACK, False, False), 'glass': (3, BLACK, False, False), 'd_glass': None,
            'disk': (1, None, True, False)}.get(mat)


def audi(obj, mat, key):
    part = obj.replace('aud_s4_00_', '')
    if any(word in part for word in ('interior', 'seat', 'steering', 'fuel_', 'speed_', 'tach_')):
        return None
    wheel = 'wheel' in part
    if wheel:
        return {'tire': (1, RUBBER, True, True), 'inner_rim': (9, None, True, True),
                'outer_rim': (9, (.5, .52, .55), False, True), 'wheel_black': (1, BLACK, False, True),
                'chrome_rim': (9, (.75, .77, .8), False, True)}.get(mat, (9, (.7, .72, .75), False, True))
    return {'body': (8, (.99, .77, .045), False, False), 'chrome': (5, (.6, .62, .65), False, False),
            'window': (3, BLACK, False, False), 'black_glass': (3, BLACK, False, False),
            'black': (1, BLACK, False, False), 'rubber_trim': (1, BLACK, False, False),
            'textured_reflector': (5, (.55, .57, .6), False, False),
            'mirrorLeft': (5, (.4, .42, .45), False, False), 'mirrorRight': (5, (.4, .42, .45), False, False),
            **{m: (6, None, True, False) for m in ('reflector', 'head_light', 'detail_glass_red',
                                                   'reverse_light_lod0', 'tail_light_lod0', 'detail_glass_amber')},
            **{m: (1, None, True, False) for m in ('plastic2', 'misc', 'matte_colors', 'frame', 'emblem',
                                                   'bumper_frame', 'undercarriage')}}.get(mat)


def porsche(obj, mat, key):
    return {'CarPaint': (8, (.72, .02, .025), False, False), 'chassis': (1, None, True, False),
            'material': (6, None, True, False), 'windows': (3, BLACK, False, False), 'Interior': (9, None, True, True)}.get(mat)


def golf(obj, mat, key):
    return {'Extra20091Mtl': (6, None, True, False), 'Extra20111Mtl': (6, None, True, False),
            'Extra20041Mtl': (1, None, True, True), 'Extra20071Mtl': (8, None, True, False),
            'Extra20081Mtl': (1, None, True, False), 'Extra20161Mtl': (1, BLACK, False, False),
            'Extra20171Mtl': (1, None, True, False), 'Extra20131Mtl': (1, BLACK, False, False),
            'Extra20051Mtl': (9, None, True, True), 'Extra21Mtl': (3, BLACK, False, False),
            'Extra20141Mtl': (6, None, True, False)}.get(mat)


def holiday(obj, mat, key):
    """The family Passat: same estate, richer paint."""
    if mat == 'Paint':
        return 8, (.60, .625, .65), False, False
    return passat(obj, mat, key)


undercover = holiday


def oma(obj, mat, key):
    """Beige, with clear windows, so its interior and the people in it can be seen."""
    return {'Paint': (8, (.70, .63, .50), False, False), 'Glass': (25, BLACK, False, False),
            'Interior': (24, (.10, .10, .11) if obj == 'Object_41' else (.40, .365, .32), False, False)}.get(mat) or passat(obj, mat, key)


HILTI_RED = (.80, .012, .045)


def hilti(obj, mat, key):
    """The red company estate, with clear windows and its driver."""
    if mat == 'Paint':
        return 8, HILTI_RED, False, False
    if mat == 'Interior':
        return 24, (.10, .10, .11) if obj == 'Object_41' else (.30, .30, .31), False, False
    return oma(obj, mat, key)


def m3(obj, mat, key):
    """The E46 in Laguna Seca blue."""
    if mat == 'M305':
        return 8, (.07, .40, .70), False, False
    return bmw(obj, mat, key)


def lamborghini(obj, mat, key):
    """The model comes parked in a showroom; only the car itself is kept."""
    if mat.startswith('Lamborghini_Murcielago'):
        return 8, (.99, .72, .02), False, False
    plain = lambda kind, color, spins=False: (kind, color, False, spins)  # noqa: E731
    return {'black_aluminium': plain(1, BLACK), 'black_chrome': plain(1, (.09, .095, .1)), 'black_matte': plain(1, BLACK),
            'black_plastic': plain(1, BLACK), 'chrome': plain(5, (.6, .62, .65)), 'bottom': plain(1, BLACK),
            'windo': plain(3, BLACK), 'mirrors': plain(5, (.4, .42, .45)), 'engine': plain(3, BLACK),
            'material_46': plain(9, (.80, .82, .85), True), 'brakedisk': plain(1, (.4, .41, .43), True),
            'tire': (1, RUBBER, True, True), 'tire_side': (1, RUBBER, True, True),
            'rimlogo': (1, None, True, True), 'rimbolts': (1, None, True, True),
            'plate_F': plain(18, (.94, .95, .93)), 'plate_R': plain(18, (.94, .95, .93)),
            'exhaust': plain(5, (.35, .36, .38)), 'exhaust_bronze': plain(5, (.35, .3, .24)),
            'doorline': plain(1, BLACK),
            'taillight': plain(6, (.62, .015, .02)), 'brakelight': plain(6, (.70, .02, .025)),
            'turn_signals': plain(6, (.95, .5, .08)), 'side_turn_signals': plain(6, (.95, .5, .08)),
            **{m: (6, None, True, False) for m in ('headlight_plastic1', 'headlight_plastic2', 'hedlight1', 'hedlight2')},
            **{m: (1, None, True, False) for m in ('emblem_hood', 'grill_front', 'grill_rear', 'grill_side_1', 'grill_side_2',
                                                   'lamborghini_rear_logo', 'chrome_details')}}.get(mat)


def f430(obj, mat, key):
    """Rosso; everything that only shows through the glass is left out."""
    plain = lambda kind, color, spins=False: (kind, color, False, spins)  # noqa: E731
    word = obj.split('_')[0]
    if mat == 'rear_lights__0':
        return {'rear': plain(6, (.78, .02, .025)), '3rd brake': plain(6, (.62, .015, .02)),
                'Tube04': plain(5, (.45, .46, .48)), 'Text01': plain(5, (.6, .62, .65)),
                'Circle01': plain(6, (.9, .92, .95)), 'Circle02': plain(6, (.9, .92, .95)),
                'OilTank01': plain(6, (.9, .92, .95)), 'OilTank02': plain(6, (.9, .92, .95))}.get(word)
    if obj == 'F430_glass_0':              # clear covers off, so the headlights show
        return None
    if mat == 'black_rear' and word in ('ChamferCyl03', 'ChamferCyl04', 'ChamferBox01', 'ChamferBox02', 'Cylinder08',
                                        'Cylinder32', 'Box34', 'interior mirror'):
        return None
    return {'body_color': plain(8, (.80, .018, .022)), 'glass': plain(3, BLACK), 'black_rear': plain(1, BLACK),
            'difusor': plain(1, BLACK), 'floor': plain(1, BLACK), 'silver': plain(5, (.6, .62, .65)),
            'Metal_Chrome': plain(5, (.6, .62, .65)), '15_-_Default': (1, None, True, False),
            'black_rubber': plain(1, BLACK), 'material': plain(9, (.74, .76, .79), True), 'tyre': plain(1, RUBBER, True),
            'logo_round': (1, None, True, True), 'Metal_White_Chrome': plain(5, (.6, .62, .65), True),
            'silver_brake': plain(1, (.4, .41, .43)), 'calliper_material': plain(1, (.75, .03, .03))}.get(mat)


def turbo(obj, mat, key):
    """The 996 Turbo in cobalt blue; the studio floor and its smoke stay behind."""
    plain = lambda kind, color, spins=False: (kind, color, False, spins)  # noqa: E731
    if mat.startswith('Porsche_911'):
        return 8, (.035, .15, .50), False, False
    return {**{m: plain(1, BLACK) for m in ('black_aluminium', 'black_chrome', 'black_matte', 'black_plastic', 'bottom', 'f_plastic1',
                                            'f_plastic2', 'grill', 'r_plastic1', 'r_plastic2', 'radiator1', 'radiator2', 'skirt',
                                            'splitter', 'doorline', 'exhaust_hole')},
            'exhaust': plain(5, (.45, .46, .48)), 'gray_chrome': plain(1, (.35, .36, .38)), 'headlight_chrome': plain(6, (.62, .65, .70)),
            'headlights': (6, None, True, False), 'brakelights': (6, None, True, False), 'side_turn_lights': plain(6, (.95, .5, .08)),
            'hood_emblem': (1, None, True, False), 'Turbo': plain(5, (.6, .62, .65)), 'side_mirrors': plain(5, (.4, .42, .45)),
            'brakedisk': plain(1, (.4, .41, .43), True), 'rim1': plain(9, (.76, .78, .81), True), 'rim2': plain(9, (.70, .72, .75), True),
            'rim_bolts': plain(1, (.3, .31, .33), True), 'rim_emblem': (1, None, True, True),
            'tire': plain(1, RUBBER, True), 'tire_side': plain(1, RUBBER, True),
            'windoFS': plain(3, BLACK), 'windoR': plain(3, BLACK)}.get(mat)


def slr(obj, mat, key):
    """The SLR in silver; lamp covers off, so the four round headlights show."""
    plain = lambda kind, color, spins=False: (kind, color, False, spins)  # noqa: E731
    word = obj.rsplit('_', 1)[0]
    if word in ('RIMS', 'TYRES', 'BREAK_DISCS', 'TYRE_BOLTS'):
        return {'RIMS': plain(9, (.74, .76, .79), True), 'TYRES': plain(1, RUBBER, True),
                'BREAK_DISCS': plain(1, (.36, .37, .39), True), 'TYRE_BOLTS': plain(1, (.4, .41, .43), True)}[word]
    if word in ('FRONT_NET', 'mb_logo_net', 'FRONT_LIGHTS.001', 'BACK_BOTTOM_NET') or 'LICENSE' in word:
        return None
    if word == 'BACK_LIGHTS_GLASS':
        return plain(6, (.62, .015, .02))
    if word.startswith('BACK_LIGHTS') or word.startswith('BACK_LIGHT_'):
        return None
    if word in ('BACK_CENTER_LIGHTS', 'BACK_BOTTOM_RED_LIGHTS'):
        return plain(6, (.62, .015, .02))
    if 'back_lights.002' in mat:
        return plain(6, (.95, .5, .08))
    if word in ('FRONT_LIGHTS', 'FRONT_LIGHTS_METAL'):
        return plain(6, (.60, .63, .67) if 'METAL' in word else (.92, .94, .97))
    return {'mb_test': plain(8, (.40, .42, .45)), 'DIFFUSE': plain(1, BLACK), 'rubber': plain(1, BLACK), 'glass': plain(3, BLACK),
            'black_gloss': plain(1, BLACK), 'metal': plain(5, (.6, .62, .65)), 'mirror': plain(5, (.5, .52, .55)),
            'back_lights_mb.001': plain(6, (.85, .87, .9))}.get(mat)


def carreragt(obj, mat, key):
    plain = lambda kind, color: (kind, color, False, False)  # noqa: E731
    return {'Union13Mtl': plain(6, (.62, .015, .02)), 'Union14Mtl': plain(6, (.62, .015, .02)),
            'Union16Mtl': plain(6, (.35, .37, .4)), 'Union17Mtl': plain(6, (.92, .94, .97)),
            'Union18Mtl': plain(6, (.95, .5, .08)), 'Union26Mtl': plain(1, BLACK), 'Union31Mtl': plain(1, BLACK),
            'Union1Mtl': plain(1, RUBBER), 'Union20Mtl': plain(3, BLACK), 'Union2Mtl': plain(5, (.6, .62, .65)),
            'Union5Mtl': plain(8, (.62, .64, .66)), 'Union6Mtl': plain(6, (.62, .015, .02)),
            'Union9Mtl': plain(1, (.07, .075, .085))}.get(mat)


def lighten(name):
    """Very fine models lose the triangles nobody can see at film size."""
    share = {'slr': {'mb_test': .45, 'tyre_rin': .22, 'mirror.001': .4, 'rubber': .5}, 'f430': {'body_color': .11, 'black_rear': .12, 'difusor': .2, 'material': .3, 'silver_brake': .1, 'glass': .4,
                      'black_rubber': .15, 'tyre': .6, 'rear_lights__0': .3}}.get(name)
    if not share:
        return
    scene = bpy.context.scene
    for mat, ratio in share.items():
        parts = [o for o in scene.objects if o.type == 'MESH' and o.active_material and o.active_material.name == mat]
        if mat == 'body_color':                # one skin that was cut into slices: sew it up first
            with bpy.context.temp_override(active_object=parts[0], object=parts[0], selected_editable_objects=parts,
                                           selected_objects=parts):
                bpy.ops.object.join()
            parts = parts[:1]
        for obj in parts:
            bpy.context.view_layer.objects.active = obj
            if mat == 'body_color':
                obj.data.attributes.remove(obj.data.attributes['custom_normal']) if 'custom_normal' in obj.data.attributes else None
                weld = obj.modifiers.new('weld', 'WELD')
                weld.merge_threshold = 1e-5
                bpy.ops.object.modifier_apply(modifier='weld')
            if len(obj.data.polygons) > 400 and 'NET' not in obj.name:
                obj.modifiers.new('thin', 'DECIMATE').ratio = ratio
                bpy.ops.object.modifier_apply(modifier='thin')
                obj.data.shade_smooth()
                obj.data.set_sharp_from_angle(angle=.7)


def repaint(name, mat, pixels):
    """Colour changes made in a texture: white Golf, number plates without a number."""
    x = pixels[:, :, :3].astype('f4')
    if (name, mat) == ('golf', 'Extra20071Mtl'):
        grey = x.mean(2, keepdims=True)
        plain = (np.ptp(x, axis=2, keepdims=True) < 26)*np.clip((grey-48)/60, 0, 1)
        clean = 236+(grey*1.42-236)*.3    # keep the panel shading, lose the grime
        x = x*(1-plain)+clean*np.array([1, 1, .985])*plain
    if (name, mat) in (('golf', 'Extra20091Mtl'), ('golf', 'Extra20111Mtl')):
        green = (x[:, :, 1] >= x[:, :, 0]) & (np.ptp(x, axis=2) < 70)
        x[green] = x[green].mean(1, keepdims=True)*np.array([.98, 1, 1.03])
    if (name, mat) == ('golf', 'Extra20051Mtl'):
        x *= np.where(x.mean(2, keepdims=True) > 90, 1.3, 1)    # brighter wheel covers
    if (name, mat) == ('golf', 'Extra20171Mtl'):
        x[60:965, 92:985] = 240
        x[60:965, 40:92] = 29, 63, 156
    if (name, mat) == ('porsche', 'chassis'):
        unit = x[90:440, 690:1024]                   # chrome inside the headlights, not porcelain
        grey = np.ptp(unit, axis=2) < 24
        unit[grey] = 255*(unit[grey]/255)**2.3*np.array([.8, .83, .88])
        lens = x[50:98, 24:232]                      # amber indicator above the red tail light
        pale = np.ptp(lens, axis=2) < 24
        lens[pale] = lens[pale].mean(1, keepdims=True)/255*np.array([255, 150, 62])
        for a, b, c, d in ((211, 252, 473, 590), (464, 516, 474, 592)):
            area = x[a:b, c:d]
            across = np.arange(d-c)
            stripe = across > d-c-17 if b > 400 else across < 17
            area[:] = 240
            area[:, stripe] = 29, 63, 156
    if (name, mat) == ('porsche', 'material'):
        x *= 1.7
        pixels[:, :, 3] = np.where(x.max(2) > 40, 255, 0)
    pixels[:, :, :3] = x.clip(0, 255)
    return pixels


def keep(name, car, layers):
    """Leave out parts that only show inside the car or carry a wrong badge."""
    tri = car.reshape(-1, 3, 16)
    middle, kind = tri[:, :, :3].mean(1), tri[:, 0, 9]
    good = np.ones(len(tri), bool)
    if name == 'porsche':
        inside = tri[:, 0, 12] > 0
        reach = np.min([np.hypot(middle[:, 1]-y, middle[:, 2]-.317) for y in (-1.188, 1.173)], axis=0)
        good = ~inside | (reach < .335) & (abs(middle[:, 0]) > .58)
        tyre = inside & (reach > .238)
        tri[tyre, :, 9], tri[tyre, :, 15], tri[tyre, :, 6:9] = 1, -1, RUBBER
        lamp = (tri[:, 0, 15] == layers.index('porsche chassis')) & (abs(middle[:, 1]) > 1.35) & (abs(middle[:, 0]) > .38)
        uv = tri[:, :, 13:15].mean(1)
        lamp &= (uv[:, 0] > .66) & (1-uv[:, 1] > .09) & (1-uv[:, 1] < .42)
        tri[lamp, :, 9] = 6
    if name in ('oma', 'hilti'):                    # dashboard and doors darker than the velour seats
        dark = (kind == 24) & (tri[:, 0, 15] < 0) & (abs(tri[:, 0, 6]-.40) < 1e-3) & ((middle[:, 1] < np.where(middle[:, 2] > .62, -.27, -.45)) | (abs(middle[:, 0]) > .66)
                                                                                         | (abs(middle[:, 0]) < .14) & (middle[:, 1] < .45))
        tri[dark, :, 6:9] = .15, .15, .16
    if name == 'carreragt':
        good = ~((kind == 3) & (middle[:, 1] < -1.2) & (middle[:, 2] < .82))
    if name == 'm3':                     # clear covers off, so the headlights show
        good = ~((kind == 3) & (middle[:, 2] < .85) & (middle[:, 1] < -1.3))
    if name == 'golf':
        good = ~((kind == 3) & (middle[:, 2] < .9) & (abs(middle[:, 1]) > 1.5))
        uv = tri[:, :, 13:15].mean(1)
        for x0, x1, y0, y1, count in ((0, .15, .27, .325, 5), (.744, .765, .213, .2225, 5),
                                      (0, .16, .36, .47, 6), (0, .1, .91, .99, 6)):
            good &= ~((uv[:, 0] > x0) & (uv[:, 0] < x1) & (1-uv[:, 1] > y0) & (1-uv[:, 1] < y1)
                      & (tri[:, 0, 15] == layers.index('golf Extra200%d1Mtl' % (7 if count == 5 else 8))))
    return tri[good].reshape(-1, 16)


def livery(car, layers):
    """Company lettering that is part of the paint: the bodywork itself carries the picture, curves, gaps and all."""
    def name_on(size, width):
        im = Image.new('RGB', (size[0]*2, size[1]*2), tuple(round(255*c) for c in HILTI_RED))
        pen = ImageDraw.Draw(im)
        font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 400)
        a, b, c, d = pen.textbbox((0, 0), 'HILTI', font=font)
        word = Image.new('L', (c-a, d-b))
        ImageDraw.Draw(word).text((-a, -b), 'HILTI', font=font, fill=255)
        wide = round(im.width*width)
        word = word.resize((wide, round(im.height*.78)), Image.Resampling.LANCZOS)
        im.paste((250, 250, 248), ((im.width-wide)//2, round(im.height*.11)), word)
        return np.asarray(im.convert('RGBA').resize((1024, 1024), Image.Resampling.LANCZOS))[::-1]

    layers['livery'] = name_on((1600, 420), .92)
    slot = len(layers)-1
    # Where the paint faces, the point in the middle, the reader's right and up, and half the width and height.
    spots = [((1, 0, 0), (0, -.235, .722), (0, 1, 0), (0, 0, 1), .335, .090),
             ((-1, 0, 0), (0, -.235, .722), (0, -1, 0), (0, 0, 1), .335, .090),
             ((0, -.35, .94), (0, -1.50, 0), (1, 0, 0), (0, 1, 0), .40, .125)]
    for facing, middle, right, up, wide, high in spots:
        facing, middle, right, up = (np.array(q, float) for q in (facing, middle, right, up))
        tri = car.reshape(-1, 3, 16)
        flat = np.stack(((tri[:, :, :3]-middle) @ right/wide, (tri[:, :, :3]-middle) @ up/high), -1)
        side = tri[:, :, :3].mean(1) @ facing
        touch = ((tri[:, 0, 9] == 8) & (tri[:, 0, 15] < 0) & (tri[:, :, 3:6].mean(1) @ facing > .45) & (side > .35)
                 & (flat.min(1) < 1).all(1) & (flat.max(1) > -1).all(1))
        out = []
        for t, f in zip(tri[touch], flat[touch]):
            inside = [np.hstack((v, g)) for v, g in zip(t, f)]
            for axis in (16, 17):
                for sign in (-1, 1):
                    keep, rest = [], []
                    for p, q in zip(inside, inside[1:]+inside[:1]):
                        a, b = 1-sign*p[axis], 1-sign*q[axis]
                        (keep if a >= 0 else rest).append(p)
                        if a*b < 0:
                            cut = p+(q-p)*a/(a-b)
                            keep.append(cut)
                            rest.append(cut)
                    for k in range(1, len(rest)-1):
                        out += [rest[0][:16], rest[k][:16], rest[k+1][:16]]
                    inside = keep
            for k in range(1, len(inside)-1):
                for p in (inside[0], inside[k], inside[k+1]):
                    row = p[:16].copy()
                    row[13:16] = *(p[16:18]*.499+.5), slot
                    out.append(row)
        print('livery', facing, touch.sum(), 'pieces', len(out)//3)
        car = np.concatenate((tri[~touch].reshape(-1, 16), np.array(out, 'f4').reshape(-1, 16)))
    return car


def lettering(size, back, ink, border=None):
    im = Image.new('RGBA', (1024, 1024), back)
    pen, wide = ImageDraw.Draw(im), Image.new('RGBA', (size[0], size[1]), back)
    pen = ImageDraw.Draw(wide)
    if border:
        pen.rectangle((0, 0, size[0]-1, size[1]-1), outline=border, width=size[1]//16)
    font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', int(size[1]*.62))
    while pen.textlength('FAHRSCHULE', font=font) > size[0]*.9:
        font = font.font_variant(size=font.size-2)
    pen.text((size[0]/2, size[1]/2), 'FAHRSCHULE', font=font, fill=ink, anchor='mm')
    return np.asarray(wide.resize((1024, 1024), Image.Resampling.LANCZOS))[::-1]


def school(car, layers):
    """Driving school signs: a lit roof sign, magnets that follow the doors, and a rear window strip."""
    from scipy.interpolate import griddata
    red, white = '#D3121C', '#FAFAF6'
    layers['roof sign'] = lettering((1500, 420), white, red, red)
    layers['magnet'] = lettering((1600, 300), red, white)
    roof_slot, magnet_slot = len(layers)-2, len(layers)-1
    out = []

    def patch(points, normal, slot, kind, color=(1, 1, 1)):
        """points[row][column] from bottom left to top right as the viewer reads it."""
        rows, cols = len(points)-1, len(points[0])-1
        for i in range(rows):
            for j in range(cols):
                for a, b in ((0, 0), (0, 1), (1, 1), (1, 1), (1, 0), (0, 0)):
                    out.append([*points[i+a][j+b], *normal, *color, kind, 0, 0, 0,
                                (j+b)/cols, (i+a)/rows, slot])

    solid = car[(car[:, 9] == 8) & (car[:, 5] > .75)]
    here = solid[(abs(solid[:, 0]) < .4) & (abs(solid[:, 1]-.1) < .3)]
    top = float(here[:, 2].max())
    # Tapered sign on two feet, across the roof.
    y0, low, high = .08, top+.035, top+.215
    def ring(z, half, deep):
        return [np.array([sx*half, y0+sy*deep, z]) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    a, b = ring(low, .37, .085), ring(high, .345, .05)
    patch([[a[0], a[1]], [b[0], b[1]]], (0, -.98, .19), roof_slot, 18)
    patch([[a[2], a[3]], [b[2], b[3]]], (0, .98, .19), roof_slot, 18)
    patch([[a[1], a[2]], [b[1], b[2]]], (.99, 0, .14), -1, 8, (.95, .95, .93))
    patch([[a[3], a[0]], [b[3], b[0]]], (-.99, 0, .14), -1, 8, (.95, .95, .93))
    patch([[b[0], b[1]], [b[3], b[2]]], (0, 0, 1), -1, 8, (.95, .95, .93))
    for x in (-.24, .24):
        f, g = ([np.array([x+sx*.045, y0+sy*.07, z]) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                for z in (top-.03, low+.002))
        for i, n in enumerate(((0, -1, 0), (1, 0, 0), (0, 1, 0), (-1, 0, 0))):
            patch([[f[i], f[(i+1) % 4]], [g[i], g[(i+1) % 4]]], n, -1, 1, BLACK)
    # Door magnets, laid on the real door surface.
    for side in (-1, 1):
        skin = car[(car[:, 9] == 8) & (car[:, 3]*side > .3) & (car[:, 0]*side > .6)]
        ys, zs = np.linspace(-.52, .38, 13), np.linspace(.55, .72, 5)
        grid = [[(y*side, z) for y in ys] for z in zs]
        if side < 0:
            grid = [[(y, z) for y in ys[::-1]] for z in zs]
        flat = np.array(grid).reshape(-1, 2)
        # Magnets are stiff: a gentle curve just outside the outermost sheet metal.
        near = skin[(skin[:, 1] > -.6) & (skin[:, 1] < .46) & (skin[:, 2] > .5) & (skin[:, 2] < .76)]
        basis = lambda q: np.column_stack((np.ones(len(q)), q[:, 0], q[:, 1], q[:, 0]**2, q[:, 1]**2))
        fit = np.linalg.lstsq(basis(near[:, 1:3]), abs(near[:, 0]), rcond=None)[0]
        over = abs(near[:, 0])-basis(near[:, 1:3]) @ fit
        x = basis(flat) @ fit+np.quantile(over, .97)+.006
        pts = np.column_stack((x*side, flat)).reshape(len(zs), len(ys), 3)
        patch(pts, (side, 0, .05), magnet_slot, 18)
    # The front windows are wound down in this model: close them in the plane of the rear ones.
    for side in (-1, 1):
        pane = car[(car[:, 9] == 3) & (car[:, 0]*side > .4) & (car[:, 3]*side > .5) & (car[:, 1] < 1.2)]
        lay = np.linalg.lstsq(np.column_stack((np.ones(len(pane)), pane[:, 1:3])), pane[:, 0], rcond=None)[0]
        at = lambda y, z: np.array([lay @ (1, y, z)-side*.04, y, z])
        front = [at(-.8, .86), at(-.12, 1.31)]
        back = [at(.5, .86), at(.5, 1.31)]
        patch([[front[i], back[i]] for i in (0, 1)], np.median(pane[:, 3:6], axis=0), -1, 3, BLACK)
    glass = car[(car[:, 9] == 3) & (car[:, 1] > 1.2) & (car[:, 4] > .3)]
    xs, zs = np.linspace(.43, -.43, 9), np.linspace(1.0, 1.13, 4)
    flat = np.array([[(x, z) for x in xs] for z in zs]).reshape(-1, 2)
    depth = griddata(glass[:, [0, 2]], glass[:, 1], flat, 'linear')
    depth = np.where(np.isnan(depth), np.nanmedian(depth), depth)+.014
    pts = np.column_stack((flat[:, 0], depth, flat[:, 1])).reshape(len(zs), len(xs), 3)
    patch(pts, np.median(glass[:, 3:6], axis=0), magnet_slot, 18)
    print('school signs: roof', round(top, 3))
    return np.concatenate((car, np.array(out, 'f4')))


def gear(path, reduce=1.):
    """Another downloaded model as (triangles x 3 x position+normal+uv, material name per triangle, texture)."""
    known = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    parts, names, picture = [], [], None
    for obj in [o for o in bpy.data.objects if o not in known and o.type == 'MESH']:
        if reduce < 1:
            shrink = obj.modifiers.new('shrink', 'DECIMATE')
            shrink.ratio = reduce
        mesh = obj.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
        mesh.calc_loop_triangles()
        world = np.array(obj.matrix_world)
        for tri in mesh.loop_triangles:
            for loop, vertex in zip(tri.loops, tri.vertices):
                n = np.linalg.inv(world[:3, :3]).T @ np.array(mesh.corner_normals[loop].vector)
                uv = mesh.uv_layers.active.data[loop].uv if mesh.uv_layers else (0, 0)
                parts.append((*(world @ [*mesh.vertices[vertex].co, 1])[:3], *(n/max(np.linalg.norm(n), 1e-9)), *uv))
            names.append(obj.active_material.name.split('.')[0])
        picture = picture or texture(obj.active_material)
    return np.array(parts, 'f4').reshape(-1, 3, 8), np.array(names), picture


def wheels(car):
    """This model drives the other way and does not say which parts are wheels: turn it round and find them."""
    car[:, [0, 1, 3, 4]] *= -1
    tri = car.reshape(-1, 3, 16)
    middle, color = tri[:, :, :3].mean(1), tri[:, 0, 6]
    out = abs(middle[:, 0]-(car[:, 0].min()+car[:, 0].max())/2)
    tyre = (abs(color-RUBBER[0]) < 1e-4) & (out > 15) & (middle[:, 2] < 15.9)       # not the mirrors
    for axle in (tyre & (middle[:, 1] < -115), tyre & (middle[:, 1] > -115)):
        low, high = tri[axle][:, :, :3].min((0, 1)), tri[axle][:, :, :3].max((0, 1))
        centre, radius = (low+high)/2, (high[2]-low[2])/2
        reach = np.hypot(middle[:, 1]-centre[1], middle[:, 2]-centre[2])
        rim = (abs(color-.6) < 1e-4) & (reach < radius*.9) & (out > 15)
        tri[rim, :, 9], tri[rim, :, 6:9] = 9, (.72, .74, .77)
        tri[rim | axle, :, 12] = 1
        print('wheel', low.round(2), high.round(2), axle.sum(), rim.sum())
    return car


def level996(car):
    """This model leans on its springs with the front wheels turned: stand it upright and steer it straight."""
    def turned(rows, axis, centre):
        """Rotate rows so that the given axle direction points along x."""
        a = np.array(axis, float)/np.linalg.norm(axis)
        a *= np.sign(a[0])
        y = np.cross((0, 0, 1.), a)
        y /= np.linalg.norm(y)
        turn = np.array([a, y, np.cross(a, y)]).T
        rows[:, :3] = (rows[:, :3]-centre) @ turn+centre
        rows[:, 3:6] = rows[:, 3:6] @ turn

    def hub(rows):
        points = np.unique(rows[:, :3].round(4), axis=0)
        centre = points.mean(0)
        return centre, np.linalg.svd(points-centre, full_matrices=False)[2][2]
    turned(car, (.997, .02, -.076), np.zeros(3))
    for side in (-1, 1):
        own = (car[:, 12] > 0) & (car[:, 1] < 0) & (car[:, 0]*side > 0)
        rim = own & (abs(car[:, 6]-.76) < 1e-4)
        centre, axis = hub(car[rim])
        wheel = car[own]
        turned(wheel, axis, centre)
        car[own] = wheel
        print('front wheel', side, centre.round(3), axis.round(3))
    return car


def tube(a, b, radius, color, kind=1, sides=8):
    a, b = np.array(a, float), np.array(b, float)
    along = (b-a)/np.linalg.norm(b-a)
    u = np.cross(along, [0, 0, 1] if abs(along[2]) < .9 else [1, 0, 0])
    u /= np.linalg.norm(u)
    v = np.cross(along, u)
    ring = [np.cos(k*2*np.pi/sides)*u+np.sin(k*2*np.pi/sides)*v for k in range(sides+1)]
    out = []
    for m, n in zip(ring, ring[1:]):
        for end, d in ((a, m), (b, m), (b, n), (b, n), (a, n), (a, m)):
            out.append([*(end+d*radius), *d, *color, kind, 0, 0, 0, 0, 0, -1])
    return out


def foxtail(root, long=.62):
    """Fur: thousands of fine hairs along a tapering tail. Kind 20 swings in the wind, more towards the tip."""
    rng = np.random.default_rng(1998)
    out, count = [], 9000
    f = rng.uniform(0, 1, count)**.85
    turn = rng.uniform(0, 2*np.pi, count)
    # Slim at the string, full in the middle, pointed at the end.
    full = .014+.082*np.sin(np.pi*np.clip(f, 0, 1)**.72)**.8
    for a, t, r in zip(f, turn, full):
        side = np.array([np.cos(t), 0, np.sin(t)])
        base = np.array([0, a*long, 0])+side*r*rng.uniform(.05, .55)
        tip = base+side*r*rng.uniform(.35, .75)+np.array([0, rng.uniform(.05, .12), 0])
        across = np.cross(side, [0, 1, 0])*rng.uniform(.0022, .0045)
        shade = rng.uniform(.72, 1.16)
        fur = np.array([.86, .36, .07]) if a < .8 else np.array([.97, .93, .86])
        if .68 < a < .9:
            blend = np.clip((a-.74+rng.uniform(-.05, .05))/.12, 0, 1)
            fur = np.array([.62, .22, .05])*(1-blend)+np.array([.97, .93, .86])*blend
        for point, n, dark, reach in ((base-across, side, .62, a), (base+across, side, .62, a), (tip, side, 1.08, a+.1)):
            out.append([*(np.array(root)+point), *n, *np.clip(fur*shade*dark, 0, 1), 20, reach, 0, 0, 0, 0, -1])
    # A solid core, so no road shows between the hairs.
    rings = [(a, .012+.03*np.sin(np.pi*a**.72)**.8) for a in np.linspace(0, .97, 15)]
    for (a, r), (b, q) in zip(rings, rings[1:]):
        for k in range(10):
            c, d = (np.array([np.cos(x), 0, np.sin(x)]) for x in (k*np.pi/5, (k+1)*np.pi/5))
            fur = (.55, .2, .04) if a < .78 else (.86, .8, .72)
            for m, w, z in ((c, r, a), (d, r, a), (d, q, b), (d, q, b), (c, q, b), (c, r, a)):
                out.append([*(np.array(root)+m*w+[0, z*long, 0]), *m, *fur, 20, z, 0, 0, 0, 0, -1])
    return out


def child(hair, skin, shirt, style):
    """A cheeky face pressed against the window, drawn in the flat style of the film."""
    im = Image.new('RGBA', (1024, 1024))
    pen = ImageDraw.Draw(im)
    pen.rounded_rectangle((250, 800, 774, 1100), 150, fill=shirt)
    if style == 'plaits':
        for x in (190, 834):
            pen.ellipse((x-85, 480, x+85, 800), fill=hair)
    pen.ellipse((212, 120, 812, 720), fill=hair)
    pen.ellipse((190, 430, 290, 560), fill=skin)
    pen.ellipse((734, 430, 834, 560), fill=skin)
    pen.ellipse((242, 210, 782, 860), fill=skin)
    pen.pieslice((226, 130, 798, 640), 180, 360, fill=hair)
    if style == 'fringe':
        for x in range(262, 762, 100):
            pen.ellipse((x, 320, x+104, 450), fill=hair)
    if style == 'cap':
        pen.pieslice((206, 90, 818, 680), 180, 360, fill='#D3121C')
        pen.rounded_rectangle((180, 360, 844, 430), 34, fill='#A80E16')
    for x in (400, 624):
        pen.ellipse((x-62, 470, x+62, 610), fill='white')
        pen.ellipse((x-26, 510, x+34, 582), fill='#191B22')
    pen.ellipse((478, 590, 546, 646), fill=tuple(int(c*.86) for c in skin))
    pen.pieslice((388, 590, 636, 800), 0, 180, fill='#5A1218')
    pen.rounded_rectangle((452, 716, 572, 856), 58, fill='#F0647C')
    for x, d in ((110, 1), (914, -1)):             # palms against the glass
        pen.ellipse((x-82, 740, x+82, 910), fill=skin)
        for k in range(4):
            pen.rounded_rectangle((x-80+k*42, 640+abs(k-1.5)*16, x-46+k*42, 800), 17, fill=skin)
        pen.line((x+d*64, 830, x+d*124, 770), fill=skin, width=36)
    pen.rectangle((0, 1000, 1024, 1024), fill=(0, 0, 0, 0))
    return np.asarray(im)[::-1]


def housings(car, hubs):
    """Black wheel housings: the model leaves them open, and the sky shows through behind the wheels."""
    middle = np.repeat(car[:, :3].reshape(-1, 3, 3).mean(1), 3, axis=0)
    out = []
    for y, z, *_ in hubs.values():
        near = (np.hypot(middle[:, 1]-y, middle[:, 2]-z) < .47) & (car[:, 9] == 5) & (abs(middle[:, 1]) < 1.80)
        car[near, 6:9], car[near, 9] = BLACK, 1
        ring = [(y+.40*np.cos(q), z+.40*np.sin(q)) for q in np.linspace(-.45, np.pi+.45, 25)]
        for side in (-1, 1):
            for (b, c), (d, e) in zip(ring, ring[1:]):
                n = (0, y-b, z-c)
                for p in ((.56, y, z), (.56, b, c), (.56, d, e)):
                    out.append([side*p[0], *p[1:], side, 0, 0, *BLACK, 1, 0, 0, 0, 0, 0, -1])
                for p in ((.56, b, c), (.80, b, c), (.80, d, e), (.80, d, e), (.56, d, e), (.56, b, c)):
                    out.append([side*p[0], *p[1:], *n, *BLACK, 1, 0, 0, 0, 0, 0, -1])
    return np.concatenate((car, np.array(out, 'f4')))


def agent(hair, moustache):
    """A plain-clothes officer: sunglasses, tie, no smile."""
    im = Image.new('RGBA', (1024, 1024))
    pen = ImageDraw.Draw(im)
    skin, dark = (238, 190, 154), (206, 156, 122)
    pen.rounded_rectangle((90, 780, 934, 1200), 170, fill='#23262E')
    pen.polygon([(390, 780), (634, 780), (512, 1015)], fill='#F3F4F6')
    pen.polygon([(480, 800), (544, 800), (560, 1015), (464, 1015)], fill='#8E1420')
    pen.rectangle((430, 690, 594, 810), fill=dark)
    pen.ellipse((262, 90, 762, 640), fill=hair)
    for x in (246, 778):
        pen.ellipse((x-44, 400, x+44, 520), fill=skin)
    pen.rounded_rectangle((276, 190, 748, 770), 190, fill=skin)
    pen.pieslice((268, 90, 756, 480), 180, 360, fill=hair)
    pen.rectangle((268, 280, 330, 360), fill=hair)
    pen.rectangle((694, 280, 756, 360), fill=hair)
    for x in (396, 628):                            # aviators
        pen.rounded_rectangle((x-104, 376, x+104, 516), 50, fill='#0B0C10')
        pen.polygon([(x-66, 396), (x-20, 396), (x-62, 480), (x-82, 460)], fill='#4B5566')
    pen.rectangle((240, 392, 784, 416), fill='#0B0C10')
    pen.ellipse((470, 530, 554, 600), fill=dark)
    if moustache:
        pen.rounded_rectangle((402, 598, 622, 650), 24, fill=hair)
    pen.rounded_rectangle((430, 670, 594, 688), 9, fill='#7A3B33')
    pen.rectangle((0, 1000, 1024, 1024), fill=(0, 0, 0, 0))
    return np.asarray(im)[::-1]


def matrix_sign():
    """BITTE FOLGEN in red lamps."""
    small = Image.new('L', (76, 38))
    pen = ImageDraw.Draw(small)
    pen.fontmode = '1'
    font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 17)
    for y, word in ((10, 'BITTE'), (28, 'FOLGEN')):
        pen.text((38, y), word, font=font, fill=255, anchor='mm')
    im = Image.new('RGBA', (76*20, 38*20), '#0A0506')
    pen = ImageDraw.Draw(im)
    for y in range(38):
        for x in range(76):
            on = small.getpixel((x, y)) > 128
            pen.ellipse((x*20+2, y*20+2, x*20+18, y*20+18), fill='#FF2A18' if on else '#220A0A')
    return np.asarray(im.resize((1024, 1024), Image.Resampling.LANCZOS))[::-1]


def patrol(car, layers):
    """Two officers behind the windscreen; a sign and a blue light that only show once the alarm is on."""
    out = []

    def panel(pane, middle, half, high, slot, kind, lift):
        n = np.median(pane[:, 3:6], axis=0)
        n[0] = 0
        n /= np.linalg.norm(n)
        across = np.array([1., 0, 0])
        up = np.cross(n, across)
        up *= np.sign(up[2])
        near = pane[(abs(pane[:, 0]-middle[0]) < half) & (abs(pane[:, 2]-middle[2]) < .25)]
        middle = middle+n*(((near[:, :3]-middle) @ n).max()+lift)
        toward = -np.sign(n[1])
        for a, b in ((-1, -1), (1, -1), (1, 1), (1, 1), (-1, 1), (-1, -1)):
            out.append([*(middle+across*a*half+up*b*high), *n, 1, 1, 1, kind, 0, 0, 0, (a*toward+1)/2, (b+1)/2, slot])

    # Drape the two men over the windscreen: undistorted from the front, flush with the glass from the side.
    faces = car[car[:, 9] == 3].reshape(-1, 3, 16)[:, :, :3]
    faces = faces[(faces[:, :, 1].max(1) < -.3) & (faces[:, :, 2].min(1) > .88)].astype('f8')
    a, e, f = faces[:, 0], faces[:, 1]-faces[:, 0], faces[:, 2]-faces[:, 0]
    area = e[:, 0]*f[:, 2]-e[:, 2]*f[:, 0]
    good = abs(area) > 1e-9
    a, e, f, area = a[good], e[good], f[good], area[good]

    def pane(x, z):
        dx, dz = x-a[:, 0], z-a[:, 2]
        u, v = (dx*f[:, 2]-dz*f[:, 0])/area, (e[:, 0]*dz-e[:, 2]*dx)/area
        hit = (u > -.01) & (v > -.01) & (u+v < 1.01)
        return (a[hit, 1]+u[hit]*e[hit, 1]+v[hit]*f[hit, 1]).min()

    steps = 10
    for k, (x, hair, moustache) in enumerate(((-.25, (64, 44, 30), True), (.25, (150, 112, 62), False))):
        layers[f'agent {k}'] = agent(hair, moustache)
        grid = np.array([[pane(x+(p/steps-.5)*.33, 1.125+(q/steps-.5)*.33) for p in range(steps+1)] for q in range(steps+1)])
        for q in range(steps):
            for p in range(steps):
                for r, w in ((0, 0), (1, 0), (1, 1), (1, 1), (0, 1), (0, 0)):
                    g, h = (p+r)/steps, (q+w)/steps
                    out.append([x+(g-.5)*.33, grid[q+w, p+r]-.012, 1.125+(h-.5)*.33+.008, 0, -.53, .85, 1, 1, 1, 21, 0, 0, 0,
                                g, h, len(layers)-1])
    glass = car[(car[:, 9] == 3) & (car[:, 1] > 1.6) & (car[:, 4] > .3) & (abs(car[:, 0]) < .62)]
    y = np.interp(1.13, *zip(*sorted((float(c), float(b)) for b, c in glass[:, 1:3])))
    layers['matrix'] = matrix_sign()
    panel(glass, np.array([0, y, 1.13]), .40, .155, len(layers)-1, 22, .015)
    # Magnetic blue light on the roof, above the driver.
    solid = car[(car[:, 9] == 8) & (car[:, 5] > .8)]
    foot = np.array([-.30, -.12, float(solid[(abs(solid[:, 0]+.3) < .15) & (abs(solid[:, 1]+.12) < .3), 2].max())-.005])
    shape = [(.075, 0, 0), (.075, .025, 0), (.066, .03, 1), (.064, .10, 1), (.05, .135, 1), (.0, .15, 1)]
    for (a, z0, _), (b, z1, blue) in zip(shape, shape[1:]):
        for k in range(16):
            c, d = (np.array([np.cos(q), np.sin(q), 0]) for q in (k*np.pi/8, (k+1)*np.pi/8))
            color = (.05, .2, 1.) if blue else BLACK
            for m, w, z in ((c, a, z0), (d, a, z0), (d, b, z1), (d, b, z1), (c, b, z1), (c, a, z0)):
                out.append([*(foot+m*w+[0, 0, z]), *(m*.9+[0, 0, .4]), *color, 23, 0, 0, 0, 0, 0, -1])
    print('blue light', foot.round(3))
    return np.concatenate((car, np.array(out, 'f4')))


def limit():
    """A German 120 sign on its post, as a roadside prop."""
    im = Image.new('RGBA', (1024, 1024))
    pen = ImageDraw.Draw(im)
    pen.ellipse((8, 8, 1016, 1016), fill='#F4F5F2')
    pen.ellipse((26, 26, 998, 998), fill='#C8102E')
    pen.ellipse((150, 150, 874, 874), fill='#F4F5F2')
    font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 330)
    pen.text((512, 505), '120', font=font, fill='#111216', anchor='mm')
    out = tube((0, .05, 0), (0, .05, 3.3), .05, (.5, .53, .56))
    for a, b in ((-1, -1), (1, -1), (1, 1), (1, 1), (-1, 1), (-1, -1)):
        out.append([a*.62, 0, 2.75+b*.62, 0, -1, 0, 1, 1, 1, 18, 0, 0, 0, (a+1)/2, (b+1)/2, 0])
    np.save('limit.npy', np.array(out, 'f4'))
    np.save('limit-maps.npy', np.asarray(im)[::-1][None])


def parking():
    """The blue P of a lay-by, as a roadside prop."""
    im = Image.new('RGBA', (1024, 1024), '#F4F5F2')
    pen = ImageDraw.Draw(im)
    pen.rounded_rectangle((28, 28, 996, 996), 60, fill='#0B4DA2')
    font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 820)
    pen.text((512, 500), 'P', font=font, fill='#F4F5F2', anchor='mm')
    out = tube((0, -.05, 0), (0, -.05, 2.95), .04, (.5, .53, .56))
    for a, b in ((-1, -1), (1, -1), (1, 1), (1, 1), (-1, 1), (-1, -1)):       # seen by whoever looks back down the road
        out.append([a*-.42, 0, 2.55+b*.42, 0, 1, 0, 1, 1, 1, 18, 0, 0, 0, (a+1)/2, (b+1)/2, 0])
    np.save('parking.npy', np.array(out, 'f4'))
    np.save('parking-maps.npy', np.asarray(im)[::-1][None])


def children(car, layers):
    """Two behind the rear doors on each side and one waving out of the back."""
    looks = [((94, 54, 28), (244, 196, 160), '#2F7FD0', 'fringe'), ((232, 178, 70), (250, 208, 176), '#E9508A', 'plaits'),
             ((60, 38, 24), (232, 180, 142), '#F2B418', 'cap')]
    first = len(layers)
    for k, look in enumerate(looks):
        layers[f'child {k}'] = child(*look)
    out = []

    def stick(pane, middle, across, half, slot):
        n = np.median(pane[:, 3:6], axis=0)
        n /= np.linalg.norm(n)
        across = np.array(across, float)-n*np.dot(across, n)
        across /= np.linalg.norm(across)
        up = np.cross(n, across)
        up *= np.sign(up[2])
        near = pane[np.argsort(((pane[:, :3]-middle)**2).sum(1))[:200]]
        middle = middle+n*(np.quantile((near[:, :3]-middle) @ n, .8)+.012)
        for a, b in ((-1, -1), (1, -1), (1, 1), (1, 1), (-1, 1), (-1, -1)):
            out.append([*(middle+across*a*half+up*b*half), *n, 1, 1, 1, 21, 0, 0, 0, (a+1)/2, (b+1)/2, slot])

    for side in (-1, 1):
        pane = car[(car[:, 9] == 3) & (car[:, 0]*side > .4) & (car[:, 3]*side > .5)]
        for y, k in ((.50, 0), (1.27, 1)):
            near = pane[abs(pane[:, 1]-y) < .4]
            x = float(np.median(near[:, 0]))
            stick(near, np.array([x, y, 1.125]), (0, 1, 0), .155, first+k)
    glass = car[(car[:, 9] == 3) & (car[:, 1] > 1.6) & (car[:, 4] > .3) & (abs(car[:, 0]) < .62)]
    height = 1.12
    y = np.interp(height, *zip(*sorted((float(c), float(b)) for b, c in glass[:, 1:3])))
    stick(glass, np.array([-.30, y, height]), (1, 0, 0), .17, first+2)
    return np.concatenate((car, np.array(out, 'f4')))


def luggage(car, layers):
    """Roof box, two bicycles, the antenna with its foxtail."""
    tri = car.reshape(-1, 3, 16)       # the model's own stubby antenna makes way
    stub = (abs(tri[:, :, 0]) < .12).all(1) & (tri[:, :, 1] > 1.2).all(1) & (tri[:, :, 2] > 1.42).all(1) & (tri[:, 0, 9] == 1)
    print('old antenna', stub.sum(), 'triangles')
    car = tri[~stub].reshape(-1, 16)
    solid = car[(car[:, 9] == 8) & (car[:, 5] > .8) & (abs(car[:, 0]) < .45)]
    roof = lambda y: float(solid[abs(solid[:, 1]-y) < .25, 2].max())
    out = []

    def add(tri, kind, color, slot=-1):
        block = np.zeros((len(tri)*3, 16), 'f4')
        block[:, :6] = tri.reshape(-1, 8)[:, :6]
        block[:, 6:9], block[:, 9], block[:, 13:15], block[:, 15] = color, kind, tri.reshape(-1, 8)[:, 6:], slot
        out.extend(block)

    level = roof(.3)+.075
    for y in (-.35, .85):
        out.extend(tube((-.57, y, level-.03), (.57, y, level-.03), .015, (.13, .14, .16)))
        for x in (-.535, .535):
            out.extend(tube((x, y, roof(y)-.03), (x, y, level-.03), .022, BLACK))

    def place(tri, turn, size, middle, bottom):
        """Turn about the vertical, scale to a length along the car, then stand it on a height."""
        tri = tri.copy()
        c, s = np.cos(turn), np.sin(turn)
        spin = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
        for k in (0, 3):
            tri[:, :, k:k+3] = tri[:, :, k:k+3] @ spin.T
        flat = tri[:, :, :3].reshape(-1, 3)
        low, high = flat.min(0), flat.max(0)
        grow = np.array(size) if np.ndim(size) else np.full(3, size/(high-low)[1])
        tri[:, :, :3] = (tri[:, :, :3]-[(low[0]+high[0])/2, (low[1]+high[1])/2, low[2]])*grow+[*middle, bottom]
        return tri

    box, kinds, _ = gear('roofbox.glb')
    metre = .0254                       # drawn in inches; made narrower, as sold for estates
    middle = box[:, :, :3].mean(1)
    lettering = (kinds == 'Hard_Rough_Plastic_Black_1') & (middle[:, 2] > 8.2)
    box, kinds = box[~lettering], kinds[~lettering]
    box = place(box, -np.pi/2, (metre*.68, metre*1.12, metre*.98), (-.31, .22), level-.105)
    for word, kind, color in (('Black', 1, (.07, .075, .085)), ('Grey', 8, (.17, .185, .21)), ('Red', 8, (.6, .02, .03))):
        add(box[np.char.find(kinds, word) >= 0], kind, color)
    for path, x, turn, ratio in (('bike-red.glb', .13, np.pi/2, .7), ('bike-white.glb', .47, -np.pi/2, .3)):
        bike, _, image = gear(path, ratio)
        layers[path] = np.asarray(Image.open(io.BytesIO(image.packed_file.data)).convert('RGBA')
                                  .resize((1024, 1024), Image.Resampling.LANCZOS))[::-1].copy()
        add(place(bike, turn, 1.72, (x, .25), level-.01), 1, (1, 1, 1), len(layers)-1)
    # Whip antenna at the back of the roof, bent by the wind; the tail hangs from its tip.
    y = 1.62
    foot, bend, tip = (0, y, roof(y)-.01), (0, y+.11, roof(y)+.36), (0, y+.30, roof(y)+.62)
    out.extend(tube(foot, bend, .006, BLACK)+tube(bend, tip, .0045, BLACK)+foxtail(tip))
    print('roof', round(level, 3), 'antenna tip', np.round(tip, 3), 'extra triangles', len(out)//3)
    return np.concatenate((car, np.array(out, 'f4')))


def plates(car, layers, spots):
    """Blank German plates: spots are (front -1 or rear 1, middle height, half width, half height)."""
    layers['number plate'] = plate()[::-1]
    out = []
    for end, height, wide, high in spots:
        skin = car[(car[:, 9] == 8) & (abs(car[:, 0]) < .27) & (abs(car[:, 2]-height) < .07)
                   & (car[:, 1]*end > 1.8) & (car[:, 4]*end > .5)]
        depth = skin[:, 1]*end
        y = end*(np.median(depth)+.02)
        for a, b in ((0, 0), (1, 0), (1, 1), (1, 1), (0, 1), (0, 0)):
            out.append([(a*2-1)*wide*-end, y, height+(b*2-1)*high, 0, end, 0, 1, 1, 1, 18, 0, 0, 0, a, b, len(layers)-1])
        print('plate', end, len(skin), round(float(y), 3))
    return np.concatenate((car, np.array(out, 'f4')))


def rosso(pixels):
    """Repaint the pale blue bodywork texture; leave badges, grilles and trim alone."""
    x = pixels[:, :, :3].astype('f4')
    blue = np.clip((1-x[:, :, 0]/np.maximum(x[:, :, 2], 1)-.07)/.12, 0, 1)*(x[:, :, 2] > 34)
    light = (x.mean(2)/125)[:, :, None]
    x = x*(1-blue[:, :, None])+np.array([204, 13, 11])*light*blue[:, :, None]
    pixels[:, :, :3] = x.clip(0, 255)
    return pixels


def sticker():
    """An original yellow window sign for the tailgate."""
    im = Image.new('RGBA', (1024, 1024))
    pen = ImageDraw.Draw(im)
    pen.polygon([(512, 8), (1016, 512), (512, 1016), (8, 512)], fill='#15161A')
    pen.polygon([(512, 40), (984, 512), (512, 984), (40, 512)], fill='#FFD012')
    for y, text, size in ((372, 'BABY', 190), (520, 'AN', 120), (662, 'BORD', 190)):
        font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', size)
        pen.text((512, y), text, font=font, fill='#15161A', anchor='mm')
    return np.asarray(im)


def plate():
    im = Image.new('RGBA', (1024, 1024), '#F4F5F2')
    ImageDraw.Draw(im).rectangle((0, 0, 104, 1024), fill='#1D3F9C')
    return np.asarray(im)


def texture(material):
    shader = next((n for n in material.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    nodes = [link.from_node for link in shader.inputs['Base Color'].links]
    while nodes:
        node = nodes.pop(0)
        if node.type == 'TEX_IMAGE':
            return node.image
        nodes.extend(link.from_node for i in node.inputs for link in i.links)


def export(garage_name):
    # 'traffic' is the same Golf without its signs, in whatever colour the film asks for.
    name = {'traffic': 'golf', 'termin': 'hilti', 'pause': 'hilti'}.get(garage_name, garage_name)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if bpy.ops.import_scene.gltf(filepath=files[name]) != {'FINISHED'}:
        raise ValueError('Cannot import '+name)
    lighten(name)
    layers, chunks = {}, []
    for obj in bpy.context.scene.objects:
        if obj.type != 'MESH' or not obj.data.polygons or not obj.active_material:
            continue
        mesh, mat = obj.data, obj.active_material
        coords = np.empty(len(mesh.vertices)*3, 'f4')
        mesh.vertices.foreach_get('co', coords)
        world = np.array(obj.matrix_world)
        v = coords.reshape(-1, 3) @ world[:3, :3].T+world[:3, 3]
        mesh.calc_loop_triangles()
        loops = np.empty(3*len(mesh.loop_triangles), 'i4')
        mesh.loop_triangles.foreach_get('loops', loops)
        index = np.empty(len(mesh.loops), 'i4')
        mesh.loops.foreach_get('vertex_index', index)
        normals = np.empty(3*len(index), 'f4')
        mesh.corner_normals.foreach_get('vector', normals)
        normals = normals.reshape(-1, 3) @ np.linalg.inv(world[:3, :3])
        normals /= np.maximum(1e-12, np.linalg.norm(normals, axis=1, keepdims=True))
        uv = np.zeros((len(index), 2), 'f4')
        if mesh.uv_layers:
            flat = np.empty(2*len(index), 'f4')
            mesh.uv_layers.active.data.foreach_get('uv', flat)
            uv = flat.reshape(-1, 2)
        keys = np.zeros((len(loops)//3, 3), int)
        if name == 'veyron' and mesh.color_attributes:
            layer = mesh.color_attributes[0]
            tint = np.empty(4*len(layer.data), 'f4')
            layer.data.foreach_get('color', tint)
            tint = tint.reshape(-1, 4)[:, :3]
            pick = loops if layer.domain == 'CORNER' else index[loops]
            keys = (tint[pick[::3]]*1000).round().astype(int)
        for key in np.unique(keys, axis=0):
            rule = globals()[name](obj.name, mat.name, tuple(int(k) for k in key))
            if not rule:
                continue
            kind, color, mapped, spins = rule
            ids = loops.reshape(-1, 3)[(keys == key).all(1)].ravel()
            slot = -1
            if mapped:
                image = texture(mat)
                label = f'{name} {mat.name}' if name in ('golf', 'porsche') else image.name
                if label not in layers:
                    pixels = np.asarray(Image.open(io.BytesIO(image.packed_file.data)).convert('RGBA')
                                        .resize((1024, 1024), Image.Resampling.LANCZOS)).copy()
                    if name == 'ferrari' and mat.name == 'material_13':
                        pixels = rosso(pixels)
                    if mat.name == 'Plate.001':
                        pixels = plate()[::-1].copy()
                    layers[label] = repaint(name, mat.name, pixels)[::-1]
                slot = list(layers).index(label)
            block = np.zeros((len(ids), 16), 'f4')
            block[:, :3], block[:, 3:6] = v[index[ids]], normals[ids]
            block[:, 6:9] = color or (.6, .6, .62)
            block[:, 9], block[:, 12] = kind, spins
            block[:, 13:15], block[:, 15] = uv[ids], slot
            if mat.name == 'Plate.001':
                x = block[:, 0]
                block[:, 13] = (x-x.min())/np.ptp(x) if v[:, 1].mean() < 0 else (x.max()-x)/np.ptp(x)
                block[:, 14] = .5
            chunks.append(block)
    if name in ('oma', 'hilti'):
        import people
        chunks += people.couple(layers) if name == 'oma' else people.salesman(layers, garage_name)
    car = np.concatenate(chunks)
    if name == 'carreragt':
        car = wheels(car)
    if name == 'turbo':
        car = level996(car)
    # Real length, centred, tyres standing on the road.
    body = car[np.isin(car[:, 9], [2, 8])][:, :3]
    scale = lengths[name]/np.ptp(body[:, 1])
    tyres = car[(car[:, 12] > 0) & (car[:, 9] < 24)]
    origin = (body.min(0)+body.max(0))/2
    origin[2] = tyres[:, 2].min()
    car[:, :3] = (car[:, :3]-origin)*scale
    head = car[:, 9] > 25                # the necks that heads turn on
    car[head, 10:13] = (car[head, 10:13]-origin)*scale
    print(name, 'scale', scale.round(4), 'origin', origin.round(3))
    car = keep(name, car, list(layers))
    if name in ('passat', 'holiday', 'undercover', 'oma', 'hilti'):
        front = -1.345
        rear = car[(car[:, 12] > 0) & (car[:, 9] < 24)].copy()
        middle = (rear[:, 1].min()+rear[:, 1].max())/2
        rear[:, 1] += front-middle
        car = np.concatenate((car, rear))
    spin = (car[:, 12] > 0) & (car[:, 9] < 24)
    hubs = {}
    for axle in (-1, 1):
        own = spin & (np.sign(car[:, 1]) == axle)
        low, high = car[own, :3].min(0), car[own, :3].max(0)
        car[own, 11:13] = 0
        car[own, 10:13] = 0, (low[1]+high[1])/2, (low[2]+high[2])/2
        hubs[axle] = [round(float(q), 3) for q in (*car[own, 11:13][0], high[0], high[2]-low[2])]
    if name in ('passat', 'holiday'):
        glass = car[(car[:, 9] == 3) & (car[:, 1] > 1.75) & (abs(car[:, 0]) < .62)
                    & (car[:, 4] > .3) & (car[:, 5] > 0)]
        # Lay the sign flat on the lower left of the rear window, just proud of the glass.
        here = glass if name == 'passat' else glass[abs(glass[:, 0]-.36) < .2]
        n = np.median(here[:, 3:6], axis=0)
        n /= np.linalg.norm(n)
        across = np.array([1., 0, 0])
        if name == 'holiday':              # follow the curve of the glass
            across = across-n*n[0]
            across /= np.linalg.norm(across)
        up = np.cross(n, across)
        up *= np.sign(up[2])
        height = 1.13
        depth = np.interp(height, *zip(*sorted((float(z), float(y)) for y, z in glass[:, 1:3])))
        middle = np.array([.36, depth, height])+n*(.085 if name == 'passat' else .035)
        quad = []
        for a, b in ((-1, -1), (1, -1), (1, 1), (1, 1), (-1, 1), (-1, -1)):
            quad.append([*(middle+across*a*.17+up*b*.17), *n, 1, 1, 1, 6, 0, 0, 0,
                         (1-a)/2, (1+b)/2, len(layers)])
        layers['sticker'] = sticker()[::-1]
        car = np.concatenate((car, np.array(quad, 'f4')))
        print('sticker', middle.round(3), n.round(3))
    if name == 'audi':
        car = plates(car, layers, ((-1, .375, .26, .056), (1, .69, .17, .07)))
    if name == 'f430':
        car = plates(car, layers, ((1, .47, .26, .056),))
    if name == 'carreragt':
        car = plates(car, layers, ((1, .47, .26, .056),))
    if name == 'turbo':
        car = plates(car, layers, ((1, .43, .26, .056),))
    if name == 'slr':
        car = plates(car, layers, ((1, .70, .25, .054),))
    if name == 'm3':
        car = plates(car, layers, ((-1, .455, .26, .056), (1, .735, .25, .055)))
        car = housings(car, hubs)
    if name == 'golf':
        car[:, 0] *= .905                # this model is drawn too wide
        if garage_name == 'golf':
            car = school(car, layers)
    if name == 'holiday':
        car = children(luggage(car, layers), layers)
    if name == 'undercover':
        car = patrol(car, layers)
    if name == 'hilti':
        car = livery(car, layers)
    if name in ('audi', 'porsche', 'golf', 'holiday', 'undercover', 'oma', 'hilti', 'm3', 'lamborghini', 'f430', 'carreragt', 'turbo', 'slr', 'veyron'):
        for old, new in ((8, 14), (3, 15), (6, 16), (9, 17)):
            car[car[:, 9] == old, 9] = new
    if name == 'holiday':
        car[car[:, 15] == list(layers).index('sticker'), 9] = 18
    if garage_name == 'traffic':
        car[car[:, 9] == 14, 9] = 19
    assert np.isfinite(car).all() and np.ptp(car[:, 1]) < 5.2, np.ptp(car, axis=0)
    np.save(garage_name+'.npy', car.astype('f4'))
    np.save(garage_name+'-maps.npy', np.stack(list(layers.values())))
    print(garage_name, len(car)//3, 'triangles', len(layers), 'maps', 'size', np.ptp(car[:, :3], axis=0).round(3),
          'hubs', hubs, flush=True)


if __name__ == '__main__':
    for name in sys.argv[1:] or files:
        {'limit': limit, 'parking': parking}.get(name, lambda: export(name))()
