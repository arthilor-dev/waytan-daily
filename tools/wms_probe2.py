#!/usr/bin/env python3
"""Segunda prueba: estructura de order_product y filtros. Solo nombres de campos y conteos, nunca valores."""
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
    return type(v).__name__
j = call('getOrderList', ps=20, **R); d = j.get('data') or []
print('order_product:', shape(d[0].get('order_product')) if d else '-')
print('order_measure:', shape(d[0].get('order_measure')) if d else '-')
from collections import Counter
print('status 20 últimas:', dict(Counter(str(x.get('order_status')) for x in d)), 'intercept:', dict(Counter(str(x.get('intercept_status')) for x in d)))
print('con tracking:', sum(1 for x in d if x.get('tracking_number')), 'con picking_code:', sum(1 for x in d if x.get('picking_code')), 'con ship_time:', sum(1 for x in d if str(x.get('ship_time', '')).strip('0-: ')))
for st in ['4', '5', '8', '14']:
    try: print(f'filtro order_status={st}:', call('getOrderList', order_status=st, **R).get('totalCount'))
    except Exception as e: print(st, 'ERR', type(e).__name__)
print('sin filtro:', j.get('totalCount'))
for s in ['getProductInventory']:
    jj = call(s, ps=5); dd = jj.get('data') or []
    print(s, 'total', jj.get('totalCount'), 'hold>0:', sum(1 for x in dd if float(x.get('hold_inventory_cnt') or 0) > 0))
print('== más nombres ==')
for s in ['getProductLocationInventory', 'getProductInventoryDetail', 'getInventoryLocation', 'getLocationList', 'getProductBatch',
          'getInventoryLog', 'getPickingList', 'getWaveList', 'getProductInventoryBatch', 'getBatchInventory', 'getInventoryList', 'getStockList']:
    try: jj = call(s); print(f'{s:30s}', jj.get('ask'), str(jj.get('message'))[:40], jj.get('totalCount'), shape((jj.get('data') or [{}])[0]) if jj.get('ask') == 'Success' else '')
    except Exception as e: print(s, 'ERR', type(e).__name__)
