import os as _os
REPO = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
HERE = _os.path.join(REPO, 'tests')
OUT = _os.path.join(HERE, 'out')
_os.makedirs(OUT, exist_ok=True)
CHROME = _os.environ.get('CHROME', '/usr/bin/google-chrome')
import json, re, base64, time, threading, http.server, socketserver, datetime
from urllib.parse import urlparse, parse_qsl
from playwright.sync_api import sync_playwright

ROOT = REPO
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(self, *a): pass
socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', 8785), H); threading.Thread(target=srv.serve_forever, daemon=True).start()

def b64(d): return base64.urlsafe_b64encode(json.dumps(d).encode()).decode().rstrip('=')
today = datetime.date.today(); mon = today - datetime.timedelta(days=today.weekday())
D = lambda n: str(mon + datetime.timedelta(days=n))
T = str(today)
ME = {'id': '11111111-1111-1111-1111-111111111111', 'username': 'caleb', 'full_name': 'Caleb Vanderbeek', 'role': 'admin', 'active': True, 'on_schedule': True}
JAKE = {'id': '22222222-2222-2222-2222-222222222222', 'username': 'jake', 'full_name': 'Jake Miller', 'role': 'tech', 'active': True, 'on_schedule': True}
TONY = {'id': '33333333-3333-3333-3333-333333333333', 'username': 'tony', 'full_name': 'Tony Reyes', 'role': 'tech', 'active': True, 'on_schedule': True}
exp = int(time.time()) + 3600
TOKEN = f"{b64({'alg':'HS256','typ':'JWT'})}.{b64({'sub': ME['id'], 'role': 'authenticated', 'exp': exp, 'aud': 'authenticated'})}.sig"
USER = {'id': ME['id'], 'aud': 'authenticated', 'role': 'authenticated', 'email': 'caleb@staff.shop.invalid', 'app_metadata': {}, 'user_metadata': {}, 'created_at': '2026-12-01T00:00:00Z'}
SESSION = {'access_token': TOKEN, 'refresh_token': 'r', 'expires_in': 3600, 'expires_at': exp, 'token_type': 'bearer', 'user': USER}
ITEM = {'id': 1, 'part_number': 'LF9009', 'description': 'Lube filter, Fleetguard', 'category': 'Filters', 'bin': 'A3', 'vendor_id': 1, 'retail': 38.5, 'taxable': True, 'qty_on_hand': 6, 'reorder_point': 4, 'low_stock': False, 'active': True, 'notes': None,
        'item_costs': {'cost': 21.4}, 'vendors': {'name': 'FleetPride'}, 'item_barcodes': [{'barcode': 'S000001', 'kind': 'shop', 'created_at': '2026-12-01T00:00:00Z'}, {'barcode': '742235598207', 'kind': 'factory', 'created_at': '2026-12-02T00:00:00Z'}]}
ITEM2 = dict(ITEM, id=2, part_number='FF5488', description='Fuel filter', qty_on_hand=1, low_stock=True, retail=44)
C1 = {'id': 1, 'name': 'Prairie Haulers', 'contact_name': 'Dana', 'phone': '641-555-0100', 'email': None, 'address': '12 Main St', 'city': 'Oskaloosa', 'state': 'IA', 'zip': '52577', 'terms': 'Net 30', 'tax_exempt': False, 'notes': None, 'active': True}
C2 = dict(C1, id=2, name='Mahaska County Roads', terms='Net 30', tax_exempt=True)
C3 = dict(C1, id=3, name='Hoksbergen Farms', terms='Due on receipt')
U1 = {'id': 1, 'customer_id': 1, 'unit_number': '214', 'vin': '1FVACXDT5EHFL1234', 'year': 2014, 'make': 'Freightliner', 'model': 'M2', 'plate': None, 'notes': None, 'active': True}
U2 = dict(U1, id=2, customer_id=2, unit_number='31', vin='1FDUF5HT0KDA00031', year=2019, make='Ford', model='F-550')
U3 = dict(U1, id=3, customer_id=3, unit_number=None, vin=None, year=2022, make='Ram', model='3500')
def wo(i, c, u, st, sd, days, est, who, comp):
    return {'id': i, 'customer_id': c['id'], 'unit_id': u['id'], 'status': st, 'complaint': comp, 'cause': None, 'correction': None, 'mileage': 412000, 'engine_hours': None, 'po_number': None,
            'assigned_to': who, 'scheduled_date': sd, 'sched_days': days, 'est_hours': est, 'notes': None, 'created_at': '2026-12-08T15:00:00Z', 'completed_at': None,
            'customers': c, 'units': u, 'wo_parts': [{'qty': 2, 'unit_price': 38.5}], 'kind': 'job', 'counter_sale': False}
WOS = [wo(1001, C1, U1, 'in_progress', T, 1, 4, JAKE['id'], 'Install service body, wire strobes'),
       wo(1002, C2, U2, 'open', D(0), 3, 18, TONY['id'], 'Build out flatbed with toolboxes and headache rack'),
       wo(1003, C3, U3, 'open', None, 1, 2.5, None, 'Spray-in bedliner'),
       wo(1004, C1, U1, 'waiting_parts', D(1), 1, 3, ME['id'], 'Replace hitch, waiting on receiver'),
       wo(1005, C3, U3, 'complete', D(0), 1, 1.5, JAKE['id'], 'Mount mud flaps'),
       wo(1006, C2, U2, 'open', None, 1, 6, None, 'Plow mount and wiring'),
       dict(wo(1007, C1, U1, 'open', None, 1, 4, None, 'Quote: LED light bar and switch panel'), kind='estimate')]
PART = {'id': 1, 'work_order_id': 1001, 'item_id': 1, 'part_number': 'LF9009', 'description': 'Lube filter', 'qty': 2, 'unit_price': 38.5, 'taxable': True, 'created_at': '2026-12-10T15:00:00Z', 'work_orders': {'id': 1001, 'status': 'open', 'customers': C1}}
TXN = {'id': 1, 'item_id': 1, 'qty': -2, 'kind': 'use', 'unit_cost': 21.4, 'work_order_id': 1001, 'note': None, 'created_by': JAKE['id'], 'created_at': '2026-12-10T15:00:00Z'}
EVS = [{'id': 1, 'kind': 'time_off', 'title': 'Vacation', 'event_date': D(2), 'end_date': D(3), 'start_time': None, 'tech_id': TONY['id'], 'customer_id': None, 'notes': None, 'customers': None},
       {'id': 2, 'kind': 'appointment', 'title': 'Drop-off', 'event_date': T, 'end_date': None, 'start_time': '08:30:00', 'tech_id': None, 'customer_id': 3, 'notes': None, 'customers': {'name': 'Hoksbergen Farms'}}]
def iso(d, h, m=0):
    return datetime.datetime.combine(d, datetime.time(h, m)).astimezone(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.000Z')
lastmon = mon - datetime.timedelta(days=7)
PUNCHES = []
pid = 1
for i in range(5):
    d = lastmon + datetime.timedelta(days=i)
    PUNCHES.append({'id': pid, 'employee_id': JAKE['id'], 'clock_in': iso(d, 7), 'clock_out': iso(d, 16, 30), 'note': None, 'edited_by': None, 'edited_at': None}); pid += 1
    PUNCHES.append({'id': pid, 'employee_id': TONY['id'], 'clock_in': iso(d, 7), 'clock_out': iso(d, 15), 'note': None, 'edited_by': None, 'edited_at': None}); pid += 1
PUNCHES.append({'id': pid, 'employee_id': TONY['id'], 'clock_in': iso(lastmon + datetime.timedelta(days=5), 8), 'clock_out': None, 'note': None, 'edited_by': None, 'edited_at': None}); pid += 1
PUNCHES.append({'id': pid, 'employee_id': ME['id'], 'clock_in': iso(mon, 6, 45), 'clock_out': iso(mon, 15, 10), 'note': 'Forgot to clock out', 'edited_by': ME['id'], 'edited_at': iso(mon, 16)}); pid += 1
PUNCHES.append({'id': pid, 'employee_id': JAKE['id'], 'clock_in': iso(today, 7, 2), 'clock_out': None, 'note': None, 'edited_by': None, 'edited_at': None}); pid += 1
JOBT = [{'id': 1, 'employee_id': ME['id'], 'work_order_id': 1004, 'started_at': iso(mon, 7), 'ended_at': iso(mon, 10), 'note': None, 'work_orders': {'id': 1004, 'customers': C1}}]
LABOR = [{'id': 1, 'work_order_id': 1001, 'description': 'Install service body, wire strobes', 'hours': 3, 'rate': 125, 'employee_id': JAKE['id'], 'taxable': False}]
TABLES = {'time_punches': PUNCHES, 'job_time': JOBT, 'wo_labor': LABOR, 'profiles': [ME, JAKE, TONY], 'vendors': [{'id': 1, 'name': 'FleetPride'}], 'items': [ITEM, ITEM2], 'item_costs': [{'item_id': 1, 'cost': 21.4}], 'item_barcodes': ITEM['item_barcodes'],
          'customers': [C1, C2, C3], 'units': [U1, U2, U3], 'work_orders': WOS, 'wo_parts': [PART], 'inventory_txns': [TXN], 'schedule_events': EVS,
          'shop_settings': [{'id': 1, 'shop_name': 'Vanderbeek Truck Accessories', 'day_hours': 8, 'work_days': [1, 2, 3, 4, 5], 'labor_rate': 125, 'week_start': 1, 'ot_after': 40}]}
calls = []
BACKUP_FILES = [{'name': 'shop-data-2026-12-06.zip', 'id': 'a', 'metadata': {'size': 48211}}, {'name': 'shop-data-2026-11-29.zip', 'id': 'b', 'metadata': {'size': 47002}}]
TABLES['backup_log'] = [{'id': 2, 'made_at': '2026-12-06T08:00:04Z', 'kind': 'weekly', 'file': 'shop-data-2026-12-06.zip', 'row_count': 1200, 'bytes': 48211}]
TABLES['job_templates'] = []
def filt(rows, url):
    for k, v in parse_qsl(urlparse(url).query):
        if not rows or k not in rows[0]: continue
        op, _, val = v.partition('.')
        def f(r):
            x = r[k]
            if op == 'eq': return str(x).lower() == val.lower()
            if op == 'neq': return str(x) != val
            if op == 'is': return x is None if val == 'null' else True
            if op in ('gte', 'lte', 'lt', 'gt'):
                if x is None: return False
                a, b = (float(x), float(val)) if re.match(r'^-?[\d.]+$', val) else (str(x), val)
                return {'gte': a >= b, 'lte': a <= b, 'lt': a < b, 'gt': a > b}[op]
            if op == 'in': return str(x) in val.strip('()').split(',')
            return True
        rows = [r for r in rows if f(r)]
    return rows
def handle(route, request):
    url = request.url; m = re.search(r'/(rest/v1|auth/v1|functions/v1|realtime/v1|storage/v1)/([^?]*)', url)
    if not m: return route.abort()
    kind, path = m.group(1), m.group(2)
    try: pdata = request.post_data
    except Exception: pdata = 'BINARY:' + str(len(request.post_data_buffer or b''))
    calls.append((request.method, kind, path, pdata))
    hdr = {'content-type': 'application/json', 'access-control-allow-origin': '*', 'access-control-expose-headers': 'content-range'}
    if request.method == 'OPTIONS': return route.fulfill(status=200, headers={**hdr, 'access-control-allow-headers': '*', 'access-control-allow-methods': '*'})
    if kind == 'auth/v1':
        if path.startswith('token'): return route.fulfill(status=200, headers=hdr, body=json.dumps(SESSION))
        if path == 'user': return route.fulfill(status=200, headers=hdr, body=json.dumps(USER))
        return route.fulfill(status=204, headers=hdr, body='')
    if kind == 'storage/v1':
        if path.startswith('object/list/'):
            return route.fulfill(status=200, headers=hdr, body=json.dumps(BACKUP_FILES if path.endswith('backups') else []))
        if path.startswith('object/backups/') and request.method == 'GET':
            return route.fulfill(status=200, headers={'content-type': 'application/zip', 'access-control-allow-origin': '*'}, body=b'PK\x05\x06' + b'\x00' * 18)
        if path.startswith('object/sign/') and request.method == 'GET':
            return route.fulfill(status=200, headers={'content-type': 'image/jpeg', 'access-control-allow-origin': '*'}, path=_os.path.join(REPO, 'tests/sample.jpg'))
        if path.startswith('object/sign/'):
            paths = json.loads(pdata or '{}').get('paths', [])
            return route.fulfill(status=200, headers=hdr, body=json.dumps([{'path': p_, 'signedURL': '/object/sign/wo-photos/' + p_ + '?token=x', 'error': None} for p_ in paths]))
        if request.method == 'DELETE': return route.fulfill(status=200, headers=hdr, body='[]')
        return route.fulfill(status=200, headers=hdr, body=json.dumps({'Key': path, 'Id': 'x'}))
    if kind == 'functions/v1' and path == 'backup': return route.fulfill(status=200, headers=hdr, body=json.dumps({'file': 'shop-data-x.zip', 'rows': 1234, 'bytes': 52000}))
    if kind != 'rest/v1': return route.fulfill(status=200, headers=hdr, body='{"ok":true}')
    if request.method == 'PATCH' and path == 'shop_settings' and pdata:
        TABLES['shop_settings'][0].update(json.loads(pdata))
    if path.startswith('rpc/'):
        fn = path[4:]
        body = {'shop_status': [{'employee_id': JAKE['id'], 'shift_since': iso(today, 7, 2), 'work_order_id': 1001, 'job_since': iso(today, 7, 10)}], 'wo_time': [{'employee_id': JAKE['id'], 'hours': 2.5, 'running': True}],
                'clock_in': {'id': 99, 'clock_in': iso(today, 8)}, 'start_job': {'id': 9}, 'stop_job': {}, 'clock_out': {}, 'setup_needed': False, 'find_item': [ITEM] if 'NOPE' not in (pdata or '') else [], 'receive_stock': 9, 'set_stock_count': 5, 'import_items': {'inserted': 3, 'updated': 0}, 'import_customers': {'inserted': 2, 'skipped': 0}}.get(fn, {})
        if fn in RPC_EXTRA: body = RPC_EXTRA[fn]
        return route.fulfill(status=200, headers=hdr, body=json.dumps(body))
    rows = filt(TABLES.get(path, []), url)
    accept = request.headers.get('accept', '')
    if request.method == 'HEAD': return route.fulfill(status=200, headers={**hdr, 'content-range': f'0-0/{len(rows)}'}, body='')
    if request.method in ('PATCH', 'POST', 'DELETE') and 'vnd.pgrst.object' not in accept: return route.fulfill(status=204, headers=hdr, body='')
    if 'vnd.pgrst.object' in accept: return route.fulfill(status=200, headers=hdr, body=json.dumps(rows[0] if rows else None))
    return route.fulfill(status=200, headers={**hdr, 'content-range': f'0-{max(0,len(rows)-1)}/{len(rows)}'}, body=json.dumps(rows))

# Extra mock data for invoices, orders, photos, reports
V2 = {'id': 2, 'name': 'Knapheide'}
TABLES['vendors'] = [{'id': 1, 'name': 'FleetPride'}, V2]
for it in TABLES['items']: it.setdefault('max_qty', 0)
TABLES['shop_settings'][0].update({'tax_rate': 7, 'labor_taxable': False, 'shop_address': '1205 A Ave E\nOskaloosa, IA 52577', 'shop_phone': '641-628-9350', 'invoice_note': 'Thank you for your business.', 'time_zone': 'America/Chicago'})
dago = lambda n: str(today - datetime.timedelta(days=n))
def inv(i, c, wo_id, st, idate, due, total, paid, extra={}):
    r = {'id': i, 'work_order_id': wo_id, 'customer_id': c['id'], 'invoice_date': idate, 'due_date': due, 'terms': c['terms'], 'status': st, 'tax_rate': 7, 'tax_exempt': c['tax_exempt'],
         'parts_total': round(total * 0.6, 2), 'labor_total': round(total * 0.4, 2), 'taxable_total': round(total * 0.6, 2), 'tax': 0, 'total': total, 'paid': paid, 'balance': round(total - paid, 2),
         'po_number': 'PO-4471' if i == 5001 else None, 'unit_label': 'Unit 214, 2014 Freightliner M2', 'notes': None, 'created_at': idate + 'T15:00:00Z', 'voided_at': None, 'void_reason': None, 'customers': c}
    r.update(extra); return r
INVS = [inv(5001, C3, 1005, 'open', T, T, 120.37, 0), inv(5002, C1, 1001, 'open', dago(45), dago(15), 1850, 500), inv(5003, C2, 1002, 'paid', dago(20), dago(20), 960, 960),
        inv(5004, C1, 1004, 'void', dago(10), dago(10), 300, 0, {'voided_at': dago(9) + 'T10:00:00Z', 'void_reason': 'Wrong unit'}), inv(5005, C2, 1006, 'open', dago(100), dago(95), 4200, 0)]
LINES = [{'id': 1, 'invoice_id': 5001, 'kind': 'part', 'part_number': 'LF9009', 'description': 'Lube filter, Fleetguard', 'qty': 2, 'unit_price': 38.5, 'unit_cost': 21.4, 'taxable': True, 'item_id': 1, 'employee_id': None, 'line_total': 77, 'sort': 1},
         {'id': 2, 'invoice_id': 5001, 'kind': 'labor', 'part_number': None, 'description': 'Mount mud flaps', 'qty': 0.3, 'unit_price': 125, 'unit_cost': None, 'taxable': False, 'item_id': None, 'employee_id': JAKE['id'], 'line_total': 37.5, 'sort': 1000000002}]
PAYS = [{'id': 1, 'invoice_id': 5002, 'amount': 500, 'method': 'check', 'reference': '10442', 'paid_on': dago(30), 'received_by': ME['id'], 'created_at': dago(30) + 'T15:00:00Z'}]
def so(i, c, v, st, desc, **k):
    r = {'id': i, 'customer_id': c['id'], 'unit_id': 1 if c['id'] == 1 else None, 'vendor_id': v['id'], 'item_id': None, 'part_number': k.get('pn'), 'description': desc, 'qty': k.get('qty', 1), 'unit_cost': k.get('cost'), 'unit_price': k.get('price'),
         'deposit': None, 'status': st, 'vendor_ref': k.get('ref'), 'expected_date': k.get('exp'), 'ordered_at': k.get('oat'), 'arrived_at': None, 'work_order_id': k.get('wo'), 'notes': None, 'created_at': dago(5) + 'T15:00:00Z',
         'customers': {'id': c['id'], 'name': c['name']}, 'vendors': {'name': v['name']}, 'units': U1 if c['id'] == 1 else None}
    return r
F1 = {'id': 1, 'name': 'FleetPride'}
SOS = [so(1, C1, F1, 'to_order', 'Aluminum underbody toolbox 36in', pn='BUY-1702405', qty=2, cost=240, price=349),
       so(2, C1, V2, 'ordered', 'Headache rack, black', pn='KN-HR84', cost=610, price=899, ref='SO-88231', exp=D(3), oat=dago(3) + 'T14:00:00Z'),
       so(3, C3, F1, 'arrived', 'Whelen strobe kit', pn='WH-ION4', qty=1, cost=180, price=289, oat=dago(6) + 'T14:00:00Z'),
       so(4, C2, V2, 'on_wo', 'Flatbed side rails', pn='KN-SR12', qty=2, cost=150, price=225, wo=1002, oat=dago(12) + 'T14:00:00Z')]
POS = [{'id': 2001, 'vendor_id': 1, 'status': 'draft', 'vendor_ref': None, 'ordered_at': None, 'expected_date': None, 'notes': None, 'created_at': dago(1) + 'T15:00:00Z', 'vendors': {'id': 1, 'name': 'FleetPride', 'phone': '641-555-0199', 'email': 'orders@example.com'}, 'po_lines': [{'qty': 4, 'qty_received': 0, 'unit_cost': 20}]},
       {'id': 2002, 'vendor_id': 2, 'status': 'ordered', 'vendor_ref': 'SO-88231', 'ordered_at': dago(3) + 'T14:00:00Z', 'expected_date': D(3), 'notes': None, 'created_at': dago(3) + 'T14:00:00Z', 'vendors': {'id': 2, 'name': 'Knapheide', 'phone': None, 'email': None}, 'po_lines': [{'qty': 1, 'qty_received': 0, 'unit_cost': 610}]}]
POL = [{'id': 1, 'po_id': 2001, 'item_id': 2, 'special_order_id': None, 'part_number': 'FF5488', 'description': 'Fuel filter', 'qty': 4, 'qty_received': 0, 'unit_cost': 20, 'items': {'part_number': 'FF5488', 'description': 'Fuel filter', 'qty_on_hand': 1, 'bin': 'A4'}, 'special_orders': None},
       {'id': 2, 'po_id': 2002, 'item_id': None, 'special_order_id': 2, 'part_number': 'KN-HR84', 'description': 'Headache rack, black', 'qty': 1, 'qty_received': 0, 'unit_cost': 610, 'items': None, 'special_orders': {'id': 2, 'customer_id': 1, 'customers': {'name': C1['name']}}, 'purchase_orders': {'status': 'ordered'}},
       {'id': 3, 'po_id': 2002, 'item_id': 1, 'special_order_id': None, 'part_number': 'LF9009', 'description': 'Lube filter', 'qty': 6, 'qty_received': 2, 'unit_cost': 21, 'items': {'part_number': 'LF9009', 'description': 'Lube filter', 'qty_on_hand': 6, 'bin': 'A3'}, 'special_orders': None}]
PHOTOS = [{'id': 1, 'work_order_id': 1001, 'path': '1001/1-a.jpg', 'caption': 'Driver side before', 'taken_by': JAKE['id'], 'created_at': dago(1) + 'T15:00:00Z'},
          {'id': 2, 'work_order_id': 1001, 'path': '1001/2-b.jpg', 'caption': None, 'taken_by': ME['id'], 'created_at': dago(1) + 'T16:00:00Z'}]
TABLES['wo_parts'].append(dict(PART, id=2, work_order_id=1003, item_id=2, part_number='FF5488', description='Fuel filter', qty=1, unit_price=44, taxable=True))
TABLES['vendors'] = [{'id': 1, 'name': 'FleetPride', 'terms': 'Net 30', 'phone': '641-555-0199', 'email': 'orders@example.com', 'address': 'PO Box 847\nWichita, KS 67201', 'account_no': 'VTA-2210', 'notes': None, 'created_at': dago(90) + 'T00:00:00Z'},
                     {'id': 2, 'name': 'Knapheide', 'terms': 'Net 15', 'phone': None, 'email': None, 'address': None, 'account_no': None, 'notes': None, 'created_at': dago(90) + 'T00:00:00Z'}]
TABLES['shop_settings'][0]['next_check'] = 10501
VB = lambda i, v, num, amt, bdate, due, st='open', pid=None, po=None: {'id': i, 'vendor_id': v['id'], 'bill_number': num, 'bill_date': bdate, 'due_date': due, 'amount': amt, 'po_id': po, 'memo': None, 'status': st, 'payment_id': pid,
    'created_at': bdate + 'T12:00:00Z', 'vendors': {'id': v['id'], 'name': v['name'], 'terms': v['terms']}}
TABLES['vendor_bills'] = [VB(1, TABLES['vendors'][0], 'FP-88213', 412.18, dago(25), D(1), po=2001), VB(2, TABLES['vendors'][0], 'CM-4410', -20, dago(10), dago(10)),
                          VB(3, TABLES['vendors'][1], 'K-55102', 610, dago(5), D(8)), VB(4, TABLES['vendors'][0], 'FP-87001', 1200, dago(40), dago(10), 'paid', 1)]
TABLES['vendor_payments'] = [{'id': 1, 'vendor_id': 1, 'paid_on': dago(3), 'method': 'check', 'reference': '10500', 'amount': 1200, 'memo': None, 'voided_at': None, 'void_reason': None, 'created_at': dago(3) + 'T12:00:00Z',
                              'vendors': {'name': 'FleetPride', 'address': 'PO Box 847\nWichita, KS 67201', 'account_no': 'VTA-2210'}, 'vendor_bills': [{'id': 4}]}]
TABLES.update({'invoices': INVS, 'invoice_lines': LINES, 'payments': PAYS, 'special_orders': SOS, 'purchase_orders': POS, 'po_lines': POL, 'wo_photos': PHOTOS})
def month_rows():
    out = []; d = today.replace(day=1)
    for i in range(12):
        m = d.month - i; y = d.year
        while m <= 0: m += 12; y -= 1
        p = 9000 + (i * 1373 % 7000); l = 5200 + (i * 911 % 4000)
        out.append({'month': f'{y}-{m:02d}-01', 'invoices': 20 + i % 9, 'parts': p, 'labor': l, 'tax': round(p * .07, 2), 'total': round(p + l + p * .07, 2)})
    return out
RPC_EXTRA = {'create_invoice': 5001, 'void_invoice': None, 'special_arrived': 1, 'special_to_wo': 1, 'po_mark_ordered': None, 'po_receive': 2, 'set_next_number': None,
             'next_numbers': {'invoice': 5006, 'work_order': 1008, 'purchase_order': 2003},
             'reorder_list': [{'item_id': 2, 'part_number': 'FF5488', 'description': 'Fuel filter', 'vendor_id': 1, 'qty_on_hand': 1, 'reorder_point': 4, 'max_qty': 0, 'on_order': 0, 'cost': 20},
                              {'item_id': 7, 'part_number': 'GRM-55', 'description': 'Grommet kit', 'vendor_id': None, 'qty_on_hand': 0, 'reorder_point': 3, 'max_qty': 10, 'on_order': 0, 'cost': 4}],
             'report_sales': month_rows(), 'report_payments': [{'month': str(today.replace(day=1)), 'method': 'check', 'amount': 18200}, {'month': str(today.replace(day=1)), 'method': 'card', 'amount': 6400}, {'month': str(today.replace(day=1)), 'method': 'cash', 'amount': 820}],
             'report_parts': [{'part_number': 'LF9009', 'description': 'Lube filter', 'qty': 40, 'revenue': 1540, 'cost': 856, 'missing_cost': 0}, {'part_number': '', 'description': 'Custom headache rack', 'qty': 1, 'revenue': 1150, 'cost': 0, 'missing_cost': 1}],
             'report_techs': [{'employee_id': JAKE['id'], 'shift_hours': 172, 'job_hours': 150, 'billed_hours': 161}, {'employee_id': TONY['id'], 'shift_hours': 160, 'job_hours': 131, 'billed_hours': 118}]}

RPC_EXTRA.update({'pay_bills': [1], 'void_vendor_payment': None})

TABLES['shop_tasks'] = [
    {'id': 1, 'title': 'Sweep the shop', 'notes': None, 'urgent': False, 'assigned_to': None, 'due_date': D(4), 'repeat': 'weekly', 'status': 'open', 'done_by': None, 'done_at': None, 'created_by': ME['id'], 'created_at': dago(5) + 'T12:00:00Z'},
    {'id': 2, 'title': 'Fix the bay 2 overhead door', 'notes': 'Opener chain slips. Call Overhead Door Co. if it is the opener board.', 'urgent': True, 'assigned_to': JAKE['id'], 'due_date': dago(1), 'repeat': 'none', 'status': 'open', 'done_by': None, 'done_at': None, 'created_by': JAKE['id'], 'created_at': dago(3) + 'T12:00:00Z'},
    {'id': 3, 'title': 'Restock shop towels', 'notes': None, 'urgent': False, 'assigned_to': ME['id'], 'due_date': None, 'repeat': 'none', 'status': 'open', 'done_by': None, 'done_at': None, 'created_by': ME['id'], 'created_at': dago(2) + 'T12:00:00Z'},
    {'id': 4, 'title': 'Empty used oil drum', 'notes': None, 'urgent': False, 'assigned_to': None, 'due_date': None, 'repeat': 'none', 'status': 'done', 'done_by': TONY['id'], 'done_at': dago(1) + 'T20:00:00Z', 'created_by': ME['id'], 'created_at': dago(6) + 'T12:00:00Z'}]
errors = []
IGN = ('fonts.g', 'ERR_', 'WebSocket', 'realtime', 'net::')
def ev(pg, h, wait=500):
    pg.evaluate(f"location.hash = '{h}'"); pg.wait_for_timeout(wait)
    txt = pg.inner_text('main')
    if 'didn’t load' in txt: errors.append(f'view {h}: {txt[:300]}')
    return txt
def last(n0, method, path):
    c = [x for x in calls[n0:] if x[0] == method and x[2] == path]
    return c[-1][3] if c else None
def need(cond, msg):
    if not cond: errors.append(msg)
def login(b, vw, name, touch):
    ctx = b.new_context(viewport={'width': vw[0], 'height': vw[1]}, has_touch=touch, device_scale_factor=2 if name == 'ipad' else 1)
    pg = ctx.new_page()
    pg.on('console', lambda m, n=name: errors.append(f'{n} console: {m.text[:300]}') if m.type == 'error' and not any(s in m.text for s in IGN) else None)
    pg.on('pageerror', lambda e, n=name: errors.append(f'{n} pageerror: {e}'))
    pg.route(re.compile(r'https://kghpyzmhvmenpoaqzwpr\.supabase\.co/.*'), handle)
    pg.goto('http://127.0.0.1:8785/index.html'); pg.wait_for_selector('#lf2', timeout=8000)
    pg.fill('#lu', 'caleb'); pg.fill('#lp', 'whatever1'); pg.click('#lf2 button')
    pg.wait_for_selector('#fsched', timeout=8000); pg.wait_for_timeout(400)
    return ctx, pg
# ---- L&J: rentals, photos, paperwork, licenses ----
def at(days, h, m=0):
    d = today + datetime.timedelta(days=days)
    return datetime.datetime.combine(d, datetime.time(h, m)).astimezone(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%S+00:00')
TABLES['shop_settings'][0]['shop_name'] = 'L&J Transport'
VANS = [
    {'id': 1, 'kind': 'van', 'van_number': '12', 'description': '2022 Ford Transit 350', 'plate': 'LJ 1012', 'vin': None, 'active': True, 'notes': None, 'day_rate': 89, 'week_rate': 450},
    {'id': 2, 'kind': 'trailer', 'van_number': '3', 'description': '16 ft car hauler', 'plate': None, 'vin': None, 'active': True, 'notes': None, 'day_rate': 65, 'week_rate': 300},
    {'id': 3, 'kind': 'truck', 'van_number': '5', 'description': '26 ft box truck', 'plate': None, 'vin': None, 'active': True, 'notes': None, 'day_rate': 149, 'week_rate': 800}]
TABLES['vans'] = VANS
def rent(i, c, v, st, o, bk, **k):
    r = {'id': i, 'customer_id': c['id'], 'van_id': v['id'], 'status': st, 'out_at': o, 'back_at': bk, 'rate_type': 'day', 'qty': 3, 'rate': 89, 'deposit': 200,
         'miles_out': None, 'miles_back': None, 'checked_out_at': None, 'checked_out_by': None, 'checked_in_at': None, 'checked_in_by': None, 'invoice_id': None, 'notes': None,
         'created_by': ME['id'], 'created_at': dago(2) + 'T12:00:00Z', 'customers': c, 'vans': v, 'invoices': None}
    r.update(k); return r
RENTS = [rent(1001, C1, VANS[0], 'reserved', at(1, 8), at(4, 17)),
         rent(1002, C3, VANS[2], 'out', at(-3, 8), at(-1, 17), checked_out_at=at(-3, 8, 10), checked_out_by=ME['id'], miles_out=41200, rate=149),
         rent(1003, C2, VANS[1], 'returned', at(-9, 8), at(-7, 17), checked_out_at=at(-9, 8), checked_in_at=at(-7, 16), miles_out=None, invoice_id=5009, rate=65, qty=2,
              invoices={'id': 5009, 'status': 'open', 'total': 139.1, 'balance': 139.1})]
TABLES['rentals'] = RENTS
TABLES['van_trips'] = [{'id': 1, 'van_id': 3, 'out_at': at(-3, 8), 'back_at': at(-1, 17), 'notes': None, 'created_by': ME['id'], 'rental_id': 1002},
                       {'id': 2, 'van_id': 1, 'out_at': at(1, 8), 'back_at': at(4, 17), 'notes': None, 'created_by': ME['id'], 'rental_id': 1001},
                       {'id': 3, 'van_id': 2, 'out_at': at(5, 8), 'back_at': at(5, 17), 'notes': 'Brakes at the shop', 'created_by': JAKE['id'], 'rental_id': None}]
TABLES['rental_photos'] = [{'id': 1, 'rental_id': 1002, 'stage': 'before', 'path': '1002/a.jpg', 'taken_by': ME['id'], 'created_at': at(-3, 8, 5)}]
TABLES['customer_licenses'] = [{'customer_id': 3, 'license_number': 'HOK123456', 'license_state': 'IA', 'expires': str(today + datetime.timedelta(days=400)), 'birth_date': None, 'notes': None}]
TABLES['customer_files'] = [{'id': 1, 'customer_id': 3, 'kind': 'license', 'path': '3/lic.jpg', 'name': 'license.jpg', 'content_type': 'image/jpeg', 'uploaded_by': ME['id'], 'created_at': dago(20) + 'T12:00:00Z'}]
TABLES['invoice_files'] = [{'id': 1, 'invoice_id': 5009, 'kind': 'agreement', 'path': '5009/agree.pdf', 'name': 'agreement-signed.pdf', 'content_type': 'application/pdf', 'uploaded_by': ME['id'], 'created_at': dago(7) + 'T12:00:00Z'}]
INVS.append(inv(5009, C2, None, 'open', dago(7), dago(7), 130, 0, {'unit_label': 'Trailer 3, 16 ft car hauler', 'parts_total': 130, 'labor_total': 0, 'taxable_total': 0}))
LINES.append({'id': 9, 'invoice_id': 5009, 'kind': 'rental', 'part_number': None, 'description': 'Trailer 3 rental, 2 days', 'qty': 2, 'unit_price': 65, 'unit_cost': None, 'taxable': True, 'item_id': None, 'employee_id': None, 'line_total': 130, 'sort': 1})
RPC_EXTRA['create_rental_invoice'] = 5009
TABLES['rental_charges'] = [{'id': 1, 'rental_id': 1002, 'description': 'Cleaning', 'qty': 1, 'amount': 45, 'taxable': True, 'created_by': ME['id'], 'created_at': at(-1, 9)},
                            {'id': 2, 'rental_id': 1003, 'description': 'Damage: cracked tail light', 'qty': 1, 'amount': 85, 'taxable': False, 'created_by': ME['id'], 'created_at': at(-7, 9)}]
LINES.append({'id': 10, 'invoice_id': 5009, 'kind': 'other', 'part_number': None, 'description': 'Damage: cracked tail light', 'qty': 1, 'unit_price': 85, 'unit_cost': None, 'taxable': False, 'item_id': None, 'employee_id': None, 'line_total': 85, 'sort': 2})
JPG = open(_os.path.join(REPO, 'tests/sample.jpg'), 'rb').read()
PDF = b'%PDF-1.4\n1 0 obj<<>>endobj\ntrailer<<>>\n%%EOF\n'
def files(pg, sel, name, data, mime):
    pg.set_input_files(sel, files=[{'name': name, 'mimeType': mime, 'buffer': data}])
def uploads(n0, bucket):
    return [c for c in calls[n0:] if c[0] == 'POST' and c[1] == 'storage/v1' and c[2].startswith('object/' + bucket + '/')]
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME, args=['--no-sandbox'])
    ctx, pg = login(b, (1180, 820), 'ipad', False)
    need(pg.query_selector('#hnav a[data-r=rentals]') is not None, 'Rentals not in the top bar')
    menu = pg.eval_on_selector_all('#nav a', 'as => as.map(a => a.dataset.r)')
    print('MENU:', menu)
    need(menu == ['schedule', 'rentals', 'invoices', 'customers', 'vans', 'account'], f'menu wrong: {menu}')
    need(pg.query_selector('#clockchip .chip') is None, 'time clock still in the menu')
    for gone in ['workorders', 'inventory', 'vault', 'time', 'employees', 'orders', 'scan', 'home']:
        pg.evaluate(f"location.hash = '{gone}'"); pg.wait_for_timeout(500)
        need(pg.query_selector('#fsched') is not None, f'#{gone} did not go to the schedule')
    # schedule board
    t = ev(pg, 'schedule', 900); print('SCHED:', t.replace('\n', ' | ')[:500])
    need('Truck 5' in t and 'Trailer 3' in t, 'units missing on the board')
    need('#1001 Prairie Haulers' in t and 'Brakes at the shop' in t, 'rental or trip missing on the board')
    need(pg.query_selector('.fs-chip.res') is not None and pg.query_selector('.fs-chip.oth') is not None, 'chip colors missing')
    pg.screenshot(path=_os.path.join(OUT, 'r-ipad-schedule.png'), full_page=True)
    td = pg.query_selector('td[data-v="2"]:not(:has(.fs-chip))')
    td.click(); pg.wait_for_selector('#rnf')
    need(pg.input_value('#rn1') == '2' and pg.input_value('#rn6') == '65.00', 'empty day did not start a rental for that unit')
    pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
    pg.click('.fs-chip.res'); pg.wait_for_timeout(700)
    need(pg.evaluate('location.hash') == '#rental-1001', 'rental chip did not open the rental')
    ev(pg, 'schedule', 700)
    pg.click('.fs-chip.oth'); pg.wait_for_selector('#vtf'); pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
    pg.click('#next'); pg.wait_for_timeout(600)
    need('Week of' in pg.inner_text('#wk'), 'week label missing')
    # invoices list
    t = ev(pg, 'invoices', 900)
    need('Counter sale' not in t and 'Work order' not in t, 'shop words left on Invoices')
    # list
    pg.evaluate("localStorage.removeItem('shop.rentTab')")
    t = ev(pg, 'rentals', 800); print('RENTALS:', t.replace('\n', ' | ')[:400])
    need('#1001' in t and 'Van 12' in t, 'reserved rental not listed')
    pg.click('#rtabs button[data-t=out]'); pg.wait_for_timeout(200)
    t = pg.inner_text('#rlist'); need('#1002' in t and 'Late' in t, 'late rental not marked')
    pg.screenshot(path=_os.path.join(OUT, 'r-ipad-rentals.png'), full_page=True)
    # new rental: unit's rate fills in, days count up, customer required
    n0 = len(calls)
    pg.click('#rnnew'); pg.wait_for_selector('#rnf')
    pg.select_option('#rn1', '3')
    pg.fill('#rn2', f'{today + datetime.timedelta(days=10)}T08:00'); pg.dispatch_event('#rn2', 'change')
    pg.fill('#rn3', f'{today + datetime.timedelta(days=13)}T17:00'); pg.dispatch_event('#rn3', 'change')
    need(pg.input_value('#rn6') == '149.00', f'day rate not filled: {pg.input_value("#rn6")}')
    need(pg.input_value('#rn5') == '4', f'days not counted: {pg.input_value("#rn5")}')
    pg.select_option('#rn4', 'week'); pg.wait_for_timeout(100)
    need(pg.input_value('#rn6') == '800.00' and pg.input_value('#rn5') == '1', 'week rate not filled')
    pg.select_option('#rn4', 'day'); pg.fill('#rn7', '300')
    pg.click('#rnf button.primary'); pg.wait_for_timeout(300)
    need(last(n0, 'POST', 'rentals') is None, 'saved without a customer')
    pg.click('#rnpick'); pg.wait_for_selector('#cq'); pg.fill('#cq', 'Hok'); pg.wait_for_selector('#cr [data-i]'); pg.click('#cr [data-i]:has-text("Hoksbergen")')
    pg.wait_for_selector('#rnf'); need('Hoksbergen' in pg.inner_text('#rncust'), 'customer not shown after picking')
    need(pg.input_value('#rn7') == '300' and pg.input_value('#rn1') == '3', 'form lost what was typed after picking customer')
    pg.click('#rnf button.primary'); pg.wait_for_timeout(600)
    body = last(n0, 'POST', 'rentals'); print('RENTAL POST:', body)
    bd = json.loads(body or '{}')
    need(bd.get('customer_id') == 3 and bd.get('van_id') == 3 and bd.get('qty') == 4 and bd.get('rate') == 149 and bd.get('deposit') == 300 and bd.get('rate_type') == 'day', 'rental not saved right')
    # a reserved rental, license missing: check out needs the box ticked
    t = ev(pg, 'rental-1001', 900); print('RENTAL 1001:', t.replace('\n', ' | ')[:500])
    need('No driver’s license on file' in t, 'missing license not warned')
    need('Make the invoice to add them' in t, 'paperwork note missing before invoice')
    pg.screenshot(path=_os.path.join(OUT, 'r-ipad-rental-reserved.png'), full_page=True)
    n0 = len(calls)
    pg.click('#rcout'); pg.wait_for_selector('#cof')
    pg.fill('#co2', '18250'); pg.click('#cof button.primary'); pg.wait_for_timeout(300)
    need(last(n0, 'PATCH', 'rentals') is None, 'checked out without ticking the license box')
    pg.check('#cof input[name=saw]'); pg.click('#cof button.primary'); pg.wait_for_timeout(500)
    body = json.loads(last(n0, 'PATCH', 'rentals') or '{}'); print('CHECK OUT:', body)
    need(body.get('status') == 'out' and body.get('miles_out') == 18250 and body.get('checked_out_by') == ME['id'], 'check out not saved right')
    # before photos
    n0 = len(calls)
    files(pg, '#pf-before', 'side.jpg', JPG, 'image/jpeg'); pg.wait_for_timeout(1500)
    need(len(uploads(n0, 'rental-photos')) == 1, 'before photo not uploaded')
    ins = json.loads(last(n0, 'POST', 'rental_photos') or '{}'); need(ins.get('stage') == 'before' and ins.get('rental_id') == 1001, f'before photo row wrong: {ins}')
    # an out rental with a license on file: check in, recount days, miles check
    t = ev(pg, 'rental-1002', 900)
    need('No driver’s license' not in t and 'IA HOK123456' in t, 'license on file not shown')
    need(pg.query_selector('#rphb [data-p]') is not None, 'before photo not shown')
    pg.click('#rphb [data-p]'); pg.wait_for_selector('.lightbox'); pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
    n0 = len(calls)
    pg.click('#rcin'); pg.wait_for_selector('#cif')
    pg.fill('#ci1', f'{today - datetime.timedelta(days=1)}T16:30'); pg.fill('#ci2', '41000'); pg.click('#cif button.primary'); pg.wait_for_timeout(300)
    need(last(n0, 'PATCH', 'rentals') is None, 'checked in with fewer miles than it went out with')
    pg.fill('#ci2', '41650'); pg.fill('#ci3', 'Small dent, rear bumper'); pg.click('#cif button.primary'); pg.wait_for_timeout(500)
    body = json.loads(last(n0, 'PATCH', 'rentals') or '{}'); print('CHECK IN:', body)
    need(body.get('status') == 'returned' and body.get('miles_back') == 41650 and body.get('qty') == 3 and body.get('notes') == 'Small dent, rear bumper', 'check in not saved right')
    n0 = len(calls)
    files(pg, '#pf-after', 'rear.jpg', JPG, 'image/jpeg'); pg.wait_for_timeout(1500)
    ins = json.loads(last(n0, 'POST', 'rental_photos') or '{}'); need(ins.get('stage') == 'after', 'after photo not saved as after')
    pg.screenshot(path=_os.path.join(OUT, 'r-ipad-rental-out.png'), full_page=True)
    # extra charges
    t = pg.inner_text('#rchg'); print('CHARGES:', t.replace('\n', ' | ')[:300])
    need('Cleaning' in t and '$45.00' in t and '$492.00' in t, 'charges or total wrong on rental')
    n0 = len(calls)
    pg.click('#chadd'); pg.wait_for_selector('#chf')
    pg.click('#chf [data-pick="0"]'); need(pg.input_value('#ch1') == 'Fuel, ', 'Fuel pick did not fill in')
    pg.fill('#ch1', 'Fuel, 12 gallons'); pg.fill('#ch2', '12'); pg.fill('#ch3', '0'); pg.click('#chf button.primary'); pg.wait_for_timeout(300)
    need(last(n0, 'POST', 'rental_charges') is None, 'saved a charge with no amount')
    pg.fill('#ch3', '4.259'); pg.click('#chf button.primary'); pg.wait_for_timeout(500)
    body = json.loads(last(n0, 'POST', 'rental_charges') or '{}'); print('CHARGE POST:', body)
    need(body.get('rental_id') == 1002 and body.get('qty') == 12 and body.get('amount') == 4.26 and body.get('taxable') is True, 'charge not saved right')
    n0 = len(calls)
    pg.click('#chadd'); pg.wait_for_selector('#chf'); pg.click('#chf [data-pick="1"]')
    need(not pg.is_checked('#chf input[name=taxable]'), 'damage should default to no tax')
    pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
    pg.click('[data-chdel="0"]'); pg.wait_for_selector('[data-ok]'); pg.click('[data-ok]'); pg.wait_for_timeout(500)
    need(any(c[0] == 'DELETE' and c[2] == 'rental_charges' for c in calls[n0:]), 'charge not removed')
    pg.screenshot(path=_os.path.join(OUT, 'r-ipad-charges.png'), full_page=True)
    # make invoice
    n0 = len(calls)
    pg.click('#rinv'); pg.wait_for_timeout(900)
    need(any(c[2] == 'rpc/create_rental_invoice' and '1002' in (c[3] or '') for c in calls[n0:]), 'invoice not made')
    need(pg.evaluate('location.hash') == '#invoice-5009', 'did not open the new invoice')
    # invoice page: rental lines and paperwork
    t = ev(pg, 'invoice-5009', 900); print('INVOICE:', t.replace('\n', ' | ')[:500])
    need('Rental' in t and 'Trailer 3 rental' in t, 'rental line missing on invoice')
    need('Parts' not in pg.inner_text('.sumbox') and 'Labor' not in pg.inner_text('.sumbox'), 'Parts/Labor shown on a rental invoice')
    need('Extra charges' in t and 'cracked tail light' in t, 'extra charges missing on invoice')
    need('agreement-signed.pdf' in t, 'paperwork not listed on invoice')
    n0 = len(calls)
    pg.click('#pwag'); files(pg, '#pwfile', 'agreement page 2.pdf', PDF, 'application/pdf'); pg.wait_for_timeout(1200)
    need(len(uploads(n0, 'paperwork')) == 1, 'paperwork not uploaded')
    ins = json.loads(last(n0, 'POST', 'invoice_files') or '{}'); print('PAPER:', ins)
    need(ins.get('kind') == 'agreement' and ins.get('invoice_id') == 5009 and ins.get('content_type') == 'application/pdf', 'paperwork row wrong')
    n0 = len(calls)
    pg.click('#pwot'); files(pg, '#pwfile', 'damage-receipt.jpg', JPG, 'image/jpeg'); pg.wait_for_timeout(1200)
    need(json.loads(last(n0, 'POST', 'invoice_files') or '{}').get('kind') == 'other', 'other paperwork kind wrong')
    pg.screenshot(path=_os.path.join(OUT, 'r-ipad-invoice.png'), full_page=True)
    n0 = len(calls)
    pg.click('#ipay'); pg.wait_for_selector('#dlg form'); print('PAY FORM:', pg.inner_text('#dlg form').replace('\n', ' | ')[:200])
    pg.click('#dlg form button.primary'); pg.wait_for_timeout(600)
    need(last(n0, 'POST', 'payments') is not None or any(c[2].startswith('rpc/') and 'pay' in c[2] for c in calls[n0:]), 'payment not recorded')
    # returned rental with an invoice shows paperwork
    t = ev(pg, 'rental-1003', 900)
    need('Invoice #5009' in t and 'agreement-signed.pdf' in t, 'returned rental missing invoice or paperwork')
    need(pg.query_selector('#chadd') is None and pg.query_selector('[data-chdel]') is None and 'void that invoice' in t, 'charges not locked on an invoiced rental')
    # customer page: license panel and New rental
    t = ev(pg, 'customer-1', 900)
    need('Work order' not in t and 'Units' not in t and 'Special order' not in t, 'shop panels left on customer page')
    need('Rentals' in t, 'rentals panel missing on customer')
    need(pg.query_selector('#crent') is not None, 'New rental button missing on customer')
    need(pg.query_selector('#clic') is not None, 'license panel missing')
    print('CUSTOMER LIC:', pg.inner_text('#clic').replace('\n', ' | ')[:300])
    need('No license on file' in pg.inner_text('#clic'), 'missing license not said')
    n0 = len(calls)
    pg.click('#licedit'); pg.wait_for_selector('#licf'); pg.fill('#li1', 'PRA778812'); pg.fill('#li2', 'ia'); pg.fill('#li3', str(today + datetime.timedelta(days=700)))
    pg.click('#licf button.primary'); pg.wait_for_timeout(500)
    body = json.loads(last(n0, 'POST', 'customer_licenses') or '{}'); print('LICENSE:', body)
    need(body.get('customer_id') == 1 and body.get('license_number') == 'PRA778812' and body.get('license_state') == 'IA', 'license not saved right')
    n0 = len(calls)
    files(pg, '#licfile', 'license-front.jpg', JPG, 'image/jpeg'); pg.wait_for_timeout(1200)
    need(len(uploads(n0, 'customer-files')) == 1 and json.loads(last(n0, 'POST', 'customer_files') or '{}').get('kind') == 'license', 'license photo not saved')
    pg.screenshot(path=_os.path.join(OUT, 'r-ipad-customer.png'), full_page=True)
    t = ev(pg, 'customer-3', 900)
    need('HOK123456' in pg.inner_html('#clic'), 'license number not shown')
    need(pg.query_selector('#clic [data-f]') is not None, 'license photo not shown')
    ctx.close()
    # phone
    ctx, pg = login(b, (390, 844), 'phone', True)
    need(pg.query_selector('#tabbar a[data-r=rentals]') is not None, 'Rentals not in phone tab bar')
    ev(pg, 'rental-1002', 900); pg.screenshot(path=_os.path.join(OUT, 'r-phone-rental.png'), full_page=True)
    sw = pg.evaluate('document.documentElement.scrollWidth'); need(sw <= 392, f'phone rental page scrolls sideways ({sw})')
    ctx.close()
    # tech: no rentals, no money, rental trips open nothing
    ME['role'] = 'tech'
    ctx, pg = login(b, (1180, 820), 'tech', False)
    need(pg.query_selector('#hnav a[data-r=rentals]') is None and pg.query_selector('#tabbar a[data-r=rentals]') is None, 'tech sees Rentals link')
    t = ev(pg, 'vans', 800)
    need('$' not in t and 'Day' not in pg.inner_text('#vlist thead'), 'tech sees rates')
    pg.click('tr[data-trip="2"]'); pg.wait_for_timeout(300)
    need(pg.evaluate('location.hash') == '#vans' and not pg.evaluate("document.getElementById('dlg').open"), 'tech opened a rental from Fleet')
    pg.evaluate("location.hash = 'rental-1001'"); pg.wait_for_timeout(700)
    need('#1001' not in pg.inner_text('main') or 'Check out' not in pg.inner_text('main'), 'tech opened a rental page')
    ctx.close()
    b.close()
srv.shutdown()
print('ERRORS:', json.dumps(errors, indent=1) if errors else 'none')
