#!/usr/bin/env python3
"""Prueba de conexión con la API del WMS 易仓. Lee el token de WMS_TOKEN (secreto de GitHub).
Solo imprime si respondió, cuántos registros hay y los NOMBRES de los campos; nunca valores ni el token."""
import os, json, urllib.request, datetime as dt
URL = 'https://wt.wms.yunwms.com/default/svc-for-api/web-service'
TOK = os.environ.get('WMS_TOKEN', '').strip()
if not TOK:
    raise SystemExit('Falta el secreto WMS_TOKEN')
hoy = dt.datetime.utcnow() - dt.timedelta(hours=6)
ini = (hoy - dt.timedelta(days=3)).strftime('%Y-%m-%d 00:00:00'); fin = hoy.strftime('%Y-%m-%d 23:59:59')
def call(service, **kw):
    body = {'service': service, 'user_token': TOK, 'page': 1, 'pageSize': 1, **kw}
    req = urllib.request.Request(URL, data=json.dumps(body).encode(), headers={'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=40) as r:
            j = json.loads(r.read().decode('utf-8', 'replace'))
    except Exception as e:
        return f'ERROR {type(e).__name__}'
    d = j.get('data'); first = d[0] if isinstance(d, list) and d else d if isinstance(d, dict) else {}
    return f"ask={j.get('ask')} msg={str(j.get('message'))[:60]} total={j.get('totalCount')} campos={sorted(first.keys()) if isinstance(first, dict) else type(first).__name__}"
rango = dict(createTimeFrom=ini, createTimeTo=fin)
print('== Documentados ==')
for s, kw in [('getOrderList', rango), ('getFeeListForYB', rango), ('getReceivingListForYB', rango), ('getReturnOrderList', rango),
              ('getWarehouseInventoryList', dict(dateFrom=ini[:10], dateTo=fin[:10]))]:
    print(f'{s:30s}', call(s, **kw))
print('== No documentados (solo lectura) ==')
for s in ['getOrderDetail', 'getOrderByCode', 'getOrderProductList', 'getOrderItemList', 'getProductInventory', 'getProductInventoryList',
          'getInventoryBatch', 'getInventoryBatchList', 'getProductBatchList', 'getLocationInventory', 'getProductList', 'getShipBatchList']:
    print(f'{s:30s}', call(s, **rango))
