"""The narration: what the caption shows, and what the voice says."""

parts = [
    [('Sommer', 'Sommer'), ('2001', 'zweitausendeins.'),
     ('Du', 'Du'), ('bist', 'bist'), ('in', 'in'), ('Deutschland', 'Deutschland'), ('auf', 'auf'),
     ('der', 'der'), ('Autobahn', 'Autobahn'), ('unterwegs', 'unterwegs.'),
     ('Du', 'Du'), ('fährst', 'fährst'), ('einen', 'einen'), ('Ferrari', 'Ferrari'),
     ('360', 'dreihundertsechzig'), ('Modena', 'Modena.')],
    [('V8', 'V acht,'), ('3,6', 'drei Komma sechs'), ('Liter', 'Liter,'), ('400', 'vierhundert'),
     ('PS', 'P S,'), ('373', 'dreihundertdreiundsiebzig'), ('Newtonmeter', 'Newtonmeter.'),
     ('In', 'In'), ('4,5', 'vier Komma fünf'), ('Sekunden', 'Sekunden'), ('auf', 'auf'), ('100', 'hundert.'),
     ('Du', 'Du'), ('fährst', 'fährst'), ('280', 'zweihundertachtzig,'), ('linke', 'linke'), ('Spur', 'Spur.')],
    [('Plötzlich', 'Plötzlich:'), ('Lichthupe', 'Lichthupe'), ('im', 'im'), ('Rückspiegel', 'Rückspiegel.'),
     ('Ein', 'Ein'), ('Bugatti', 'Bugatti'), ('Veyron', 'Weyron.'),
     ('W16', 'W sechzehn,'), ('8', 'acht'), ('Liter', 'Liter,'), ('vier', 'vier'), ('Turbos', 'Turbos.'),
     ('1001', 'Tausendundein'), ('PS', 'P S,'), ('1250', 'zwölfhundertfünfzig'), ('Newtonmeter', 'Newtonmeter.')],
    [('In', 'In'), ('2,5', 'zwei Komma fünf'), ('Sekunden', 'Sekunden'), ('auf', 'auf'), ('100', 'hundert.'),
     ('Du', 'Du'), ('machst', 'machst'), ('Platz', 'Platz.'),
     ('Doch', 'Doch'), ('selbst', 'selbst'), ('der', 'der'), ('Veyron', 'Weyron'), ('muss', 'muss'),
     ('plötzlich', 'plötzlich'), ('rechts', 'rechts'), ('rüber', 'rüber.')],
    [('Ein', 'Ein'), ('Volkswagen', 'Volkswagen'), ('Passat', 'Passat'), ('Kombi', 'Kombi.'),
     ('1,9', 'Eins Komma neun'), ('Liter', 'Liter'), ('Diesel', 'Diesel.'),
     ('130', 'Hundertdreißig'), ('PS', 'P S.'), ('Baby', 'Baby'), ('an', 'an'), ('Bord', 'Bord.'),
     ('Die', 'Die'), ('linke', 'linke'), ('Spur', 'Spur'), ('gehört', 'gehört'), ('ihm', 'ihm.'),
     ('Für', 'Für'), ('immer', 'immer.')],
]


def spoken(part):
    return ' '.join(said for _, said in parts[part])
