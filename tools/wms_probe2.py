#!/usr/bin/env python3
"""Tercera prueba: dónde vienen los SKUs de cada orden. Solo nombres de campos y conteos."""
import os, json, urllib.request, datetime as dt
URL = 'https://wt.wms.yunwms.com/default/svc-for-api/web-service'; TOK = os.environ['WMS_TOKEN'].strip()
hoy = dt.datetime.utcnow() - dt.timedelta(hours=6)
R = dict(createTimeFrom=(hoy - dt.timedelta(days=3)).strftime('%Y-%m-%d 00:00:00'), createTimeTo=hoy.strftime('%Y-%m-%d 23:59:59'))
def call(service, ps=1, **kw):
    body = {'service': service, 'user_token': TOK, 'page': 1, 'pageSize': ps, **kw}
    req = urllib.request.Request(URL, data=json.dumps(body).encode(), headers={'Content-Type': 'application/json'})
    with urllib.request.urlopen(req, timeout=60) as r: return json.loads(r.read().decode('utf-8', 'replace'))
def shape(v, d=0):
    if isinstance(v, dict): return '{' + ', '.join(f'{k}:{shape(x, d+1)}' for k, x in sorted(v.items())) + '}' if d < 3 else 'dict'
    if isinstance(v, list): return f'[{len(v)}x ' + (shape(v[0], d+1) if v else '') + ']'
    return type(v).__name__ + (f'({len(v)})' if isinstance(v, str) else '')
j = call('getOrderList', ps=100, **R); d = j.get('data') or []
op = [x.get('order_product') for x in d]
print('ordenes', len(d), 'order_product no vacío:', sum(1 for v in op if v), 'tipos:', set(type(v).__name__ for v in op))
ne = [v for v in op if v]
if ne: print('forma:', shape(ne[0]))
print('order_measure ejemplo forma:', shape(d[0].get('order_measure')) if d else '')
oc = d[0]['order_code'] if d else ''
for k in [dict(order_code=oc), dict(order_code_arr=[oc])]:
    jj = call('getOrderList', **k); dd = jj.get('data') or []
    print('por código', list(k)[0], jj.get('totalCount'), 'order_product:', shape(dd[0].get('order_product')) if dd else '-')
for k, v in [('status', '8'), ('orderStatus', '8'), ('order_status_arr', ['8'])]:
    print('filtro', k, call('getOrderList', **{k: v}, **R).get('totalCount'))
for k in ['shipTimeFrom', 'updateTimeFrom']:
    print('filtro', k, call('getOrderList', **{k: R['createTimeFrom'], k.replace('From', 'To'): R['createTimeTo']}).get('totalCount'))
jj = call('getProductInventory', ps=200); dd = jj.get('data') or []
print('inventario', jj.get('totalCount'), 'con hold>0:', sum(1 for x in dd if float(x.get('hold_inventory_cnt') or 0) > 0), 'suma hold:', sum(float(x.get('hold_inventory_cnt') or 0) for x in dd))
