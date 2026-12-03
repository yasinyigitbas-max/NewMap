"""the car catalog: look-alikes of real cars (Yasin, 3 Dec 2026), invented names, no badges, logos or plate text.
python3 tools/assetgen/catalog_cars.py -> tools/assetgen/specs/cars/*.json (paint first: ag_carpaint.py)."""
import json, os
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'specs', 'cars')
SPECS = [
    dict(name='car_volta3', car='volta3', paint='#b3171b', about='Tesla Model 3 look-alike, deep red'),
    dict(name='car_kaze', car='kaze', paint='#5b6a6e', about='Toyota RAV4 look-alike, slate grey'),
    dict(name='car_volta3_white', car='volta3', paint='#e6e6e2', about='the same model and page, pearl white (the colour is the vertex colour)'),
    dict(name='car_kaze_blue', car='kaze', paint='#2c4f7a', about='the same model and page, dark blue'),
    dict(name='car_fulmine', car='fulmine', paint='#e8b100', about='Lamborghini Huracan look-alike, yellow'),
]
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for s in SPECS:
        s['kind'] = 'car'; json.dump(s, open(os.path.join(OUT, s['name'] + '.json'), 'w'), indent=1)
    print(len(SPECS), 'specs ->', OUT)
