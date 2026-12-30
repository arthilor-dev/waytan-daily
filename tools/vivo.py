"""Avance en vivo de las picking lists. Solo consulta el WMS (getOrderList) y publica conteos en la rama 'vivo'.
El registro de este repositorio es público: aquí solo se imprimen cantidades."""
import os, sys, json, csv, time, subprocess, tempfile, urllib.request, datetime as dt, collections, re
URL = 'https://wt.wms.yunwms.com/default/svc-for-api/web-service'; CADA = 30; LIMITE = 5.4 * 3600; T0 = time.time()
def mx(): return dt.datetime.now(dt.timezone.utc).replace(tzinfo=None) - dt.timedelta(hours=6)
def ordenes(codes):
    out = {}
    for i in range(0, len(codes), 50):
        b = json.dumps({'service': 'getOrderList', 'user_token': os.environ['WMS_TOKEN'].strip(), 'page': 1, 'pageSize': 50, 'order_code_arr': codes[i:i+50]}).encode()
        with urllib.request.urlopen(urllib.request.Request(URL, data=b, headers={'Content-Type': 'application/json'}), timeout=60) as f: j = json.loads(f.read().decode('utf-8', 'replace'))
        if j.get('ask') != 'Success': raise RuntimeError('el WMS no contestó bien')
        for o in j.get('data') or []: out[o['order_code']] = o
    if len(out) < len(codes): raise RuntimeError(f'llegaron {len(out)} de {len(codes)}')
    return out
def agregadas(F, ya):
    """Pedidos con picking list de hoy que se anexaron después de armar el surtido. El código PL trae la fecha de China: la de hoy o la de mañana."""
    d = dt.date.fromisoformat(F); PLs = {(d + dt.timedelta(days=i)).strftime('%y%m%d') for i in (0, 1)}; L, p = [], 1
    while True:
        b = json.dumps({'service': 'getOrderList', 'user_token': os.environ['WMS_TOKEN'].strip(), 'page': p, 'pageSize': 500, 'createTimeFrom': f'{d - dt.timedelta(days=15)} 00:00:00', 'createTimeTo': f'{d + dt.timedelta(days=2)} 23:59:59'}).encode()
        with urllib.request.urlopen(urllib.request.Request(URL, data=b, headers={'Content-Type': 'application/json'}), timeout=60) as f: j = json.loads(f.read().decode('utf-8', 'replace'))
        if j.get('ask') != 'Success': raise RuntimeError('el WMS no contestó bien')
        x = j.get('data') or []; L += x; p += 1
        if not x or len(L) >= int(j.get('totalCount') or 0): break
    return sorted({o['order_code'] for o in L if o['order_code'] not in ya and not o['order_code'].upper().startswith('TEST') and str(o['order_status']) in ('4', '5', '6', '7', '8')
                   and str(o.get('intercept_status') or '0') in ('0', '', '3') and (m := re.match(r'PL\d(\d{6})', str(o.get('picking_code') or ''))) and m[1] in PLs})
def fila(o, tam, quien):
    it = [(x['product_barcode'], int(float(x['op_quantity']))) for x in o.get('order_product') or []]; n = sum(q for _, q in it)
    return dict(orden=o['order_code'], picking_list=o['picking_code'], piezas=n, cliente=o['customer_code'], skus=', '.join(f'{s}×{q}' for s, q in it), surtidor=quien.get(tam.get(it[0][0]) or '-', 'Agregados') if n == 1 else 'Encargado')
def sh(*a, cwd=None): return subprocess.run(a, cwd=cwd, capture_output=True, text=True)
URLG = f"https://x-access-token:{os.environ.get('GITHUB_TOKEN','')}@github.com/{os.environ.get('GITHUB_REPOSITORY','')}.git"
TR = {}   # copias por tramo de 30 s (v/<tramo>.json): cada una tiene su propia dirección, así la copia guardada de GitHub nunca sale atrasada
def espera(): time.sleep(max(1, CADA - time.time() % CADA))
def publica(d, tramo=None):
    if tramo: TR[tramo] = d; [TR.pop(k) for k in sorted(TR)[:-10]]
    with tempfile.TemporaryDirectory() as t:
        json.dump(d, open(f'{t}/avance.json', 'w'), ensure_ascii=False, separators=(',', ':'))
        os.mkdir(f'{t}/v')
        for k, v in TR.items(): json.dump(v, open(f'{t}/v/{k}.json', 'w'), ensure_ascii=False, separators=(',', ':'))
        sh('git', 'init', '-qb', 'vivo', cwd=t); sh('git', 'add', '-A', cwd=t)
        sh('git', '-c', 'user.name=robot-wantai', '-c', 'user.email=robot@users.noreply.github.com', 'commit', '-qm', 'Avance en vivo', cwd=t)
        r = sh('git', 'push', '-qf', URLG, 'vivo', cwd=t); return r.returncode == 0
def anterior():
    if sh('git', 'fetch', '-q', 'origin', 'vivo').returncode: return {}
    try: return json.loads(sh('git', 'show', 'FETCH_HEAD:avance.json').stdout)
    except Exception: return {}
def lee(f): return list(csv.DictReader(open(f'data/{f}.csv', encoding='utf-8-sig')))
def main():
    O = [x for x in lee('ordenes') if x['picking_list'].startswith('PL')]
    if not O: return print('sin picking lists')
    F = max(x['fecha'] for x in O); O = [x for x in O if x['fecha'] == F]; can = {x['orden'] for x in lee('canceladas')}; O = [x for x in O if x['orden'] not in can]
    if F != mx().strftime('%Y-%m-%d'): return print('sin surtido de hoy')
    ub = {x['sku']: x['ubicacion'] for x in lee('skus') if x['fecha'] == F}; tam = {x['sku']: x['tamano'] for x in lee('skus') if x['fecha'] == F}
    ya = {x['orden'] for f in ('ordenes', 'despachos') for x in lee(f)} | can; TT = {x['sku']: x['tamano'] for x in lee('skus')}; UU = {x['sku']: x['ubicacion'] for x in lee('skus')}; tb = 0
    Q_ = collections.defaultdict(collections.Counter)
    for x in O:
        if x['piezas'] == '1': Q_[tam.get(x['skus'].rsplit('×', 1)[0], '')][x['surtidor']] += 1
    quien = {k: c.most_common(1)[0][0] for k, c in Q_.items() if k}
    A = anterior(); H = A.get('horas', {}) if A.get('fecha') == F else {}; fallas = 0; ult = None; tp = 0
    prueba = time.time() + 480 if os.environ.get('PRUEBA') == '1' else 0
    while True:
        tramo = int(time.time() // CADA)
        try:
            if time.time() - tb > 110:   # ¿se anexaron pedidos?
                nv = agregadas(F, ya); tb = time.time()
                if nv:
                    N = [fila(o, TT, quien) for o in ordenes(nv).values()]; O += N; ya |= set(nv); print(mx().strftime('%H:%M'), 'pedidos anexados:', len(nv), flush=True)
                    for x in N:
                        for s, _ in re.findall(r'(\S+)×(\d+)', x['skus']): tam.setdefault(s, TT.get(s, '')); ub.setdefault(s, UU.get(s, ''))
            W = ordenes([x['orden'] for x in O]); fallas = 0
        except Exception as e:
            fallas += 1; print(mx().strftime('%H:%M'), 'consulta fallida', fallas, flush=True)
            if fallas >= 30: sys.exit('El WMS no contesta')
            espera(); continue
        B = []
        for x in O:
            o = W[x['orden']]; s = str(o['order_status']); inter = str(o.get('intercept_status') or '0') not in ('0', '', '3') and s != '8'
            e = 'x' if s in ('0', '14') or inter else 'd' if s == '8' else 'e' if s == '7' else 's' if s == '6' else 'p'
            if e in 'de' and x['orden'] not in H:   # update_time viene en hora de China; al dar salida cambia, por eso solo se usa si apenas se etiquetó
                try: h = dt.datetime.strptime(str(o['update_time'])[:19], '%Y-%m-%d %H:%M:%S') - dt.timedelta(hours=14)
                except ValueError: h = mx()
                H[x['orden']] = h.strftime('%H:%M') if e == 'e' and h.strftime('%Y-%m-%d') == F else ''
            B.append((x, e))
        B = [(x, e) for x, e in B if e != 'x']; hecho = lambda e: e in 'de'
        def g(k, B):
            r = {}
            for x, e in B:
                q = r.setdefault(x[k], [0, 0, 0, 0]); n = int(x['piezas']); q[0] += 1; q[1] += hecho(e); q[2] += n; q[3] += n * hecho(e)
            return [[a, *v] for a, v in sorted(r.items())]
        def cuenta(B):
            P = collections.defaultdict(lambda: [0, 0, ''])
            for x, e in B:
                if not hecho(e):
                    for s, n in re.findall(r'(\S+)×(\d+)', x['skus']): P[(s, x['surtidor'])][0] += int(n); P[(s, x['surtidor'])][1] += 1
            return dict(total=len(B), hechas=sum(hecho(e) for _, e in B), salidas=sum(e == 'd' for _, e in B), piezas=sum(int(x['piezas']) for x, _ in B), piezas_hechas=sum(int(x['piezas']) for x, e in B if hecho(e)),
                 pl=g('picking_list', B), gente=g('surtidor', B), cliente=g('cliente', B), falta=sorted([[s, ub.get(s, ''), tam.get(s, ''), q, n, w] for (s, q), (n, w, _) in P.items()], key=lambda r: (r[3], r[1], r[0])))
        # tamaño de cada orden: las de una pieza por su producto; las de varias van aparte como MULTIPLE
        T_ = lambda x: 'MULTIPLE' if int(x['piezas']) != 1 else tam.get(x['skus'].rsplit('×', 1)[0], '') or TT.get(x['skus'].rsplit('×', 1)[0], '')
        gr = collections.defaultdict(list); [gr[T_(x)].append((x, e)) for x, e in B]
        d = dict(fecha=F, **cuenta(B), horas=H, tam={k: dict(cuenta(gr[k]), ord=[x['orden'] for x, _ in gr[k]]) for k in ('CHICO', 'MEDIANO', 'GRANDE', 'MULTIPLE') if gr.get(k)})
        fin = d['hechas'] == d['total']; d['fin'] = fin; c = json.dumps(d, sort_keys=True)
        rapido = not fin or time.time() < prueba
        if c != ult or rapido or time.time() - tp > 170:
            if publica({**d, 'hora': mx().strftime('%Y-%m-%d %H:%M:%S')}, tramo if rapido else None):
                if c != ult: print(mx().strftime('%H:%M'), f"{d['hechas']}/{d['total']}", flush=True)
                ult = c; tp = time.time()
            else: print('no se pudo publicar', flush=True)
        if mx().hour >= 21: return print('fin del día')
        if time.time() - T0 > LIMITE: open(os.environ['GITHUB_OUTPUT'], 'a').write('seguir=1\n'); return print('relevo')
        espera()
main()
