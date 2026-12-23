#!/usr/bin/env python3
"""Cuarta prueba: nombres tipo batch/ubicación. Solo si responde y los NOMBRES de campos."""
import os, json, urllib.request
URL = 'https://wt.wms.yunwms.com/default/svc-for-api/web-service'; TOK = os.environ['WMS_TOKEN'].strip()
def call(service, **kw):
    body = {'service': service, 'user_token': TOK, 'page': 1, 'pageSize': 1, **kw}
    req = urllib.request.Request(URL, data=json.dumps(body).encode(), headers={'Content-Type': 'application/json'})
    with urllib.request.urlopen(req, timeout=60) as r: return json.loads(r.read().decode('utf-8', 'replace'))
names = ['getProductBatchQty', 'getProductBatchQtyList', 'getProductBatchQtyData', 'getBatchQty', 'getBatchQtyList', 'getInventoryBatchQty',
         'getProductLocation', 'getProductLocationList', 'getLocationProductList', 'getLocationProduct', 'getWarehouseLocation', 'getWarehouseLocationList',
         'getInventoryBatchList', 'getProductInventoryBatchList', 'getBatchList', 'getInventoryBatchQtyList', 'getProductBatchInventory', 'getInventory',
         'getProductStock', 'getProductInventoryLocation', 'getShelfList', 'getLocationInventoryList', 'getProductBatchQtyDataExport', 'exportProductBatchQtyData']
for s in names:
    try:
        j = call(s); d = j.get('data'); f = d[0] if isinstance(d, list) and d else d
        print(f'{s:32s}', j.get('ask'), str(j.get('message'))[:30], j.get('totalCount'), sorted(f.keys()) if isinstance(f, dict) and j.get('ask') == 'Success' else '')
    except Exception as e: print(s, 'ERR', type(e).__name__)
