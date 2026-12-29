#!/usr/bin/env python3
"""Count addresses with a brand's name on three public blocklists. Read-only, standard library only, no key.

  python3 check_lists.py              today's lists: size, overlap
  python3 check_lists.py --dns        also ask public DNS which names still answer (never contacts the sites)
  python3 check_lists.py --history    also rebuild, from snapshots.csv, what MetaMask's list used to hold (about 280 MB)
  --name kalshi                       another brand (--history works for any name)
  --show                              print the names, with dots written as [.]; do not visit them

An address on a list was reported by someone. We did not verify each one. MIT licence.
"""
import argparse, collections, csv, ipaddress, json, os, re, time, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor

RAW = 'https://raw.githubusercontent.com/'
LISTS = {'MetaMask': 'MetaMask/eth-phishing-detect/{}/src/config.json',
         'destroylist': 'phishdestroy/destroylist/{}/list.json',
         'ScamSniffer': 'scamsniffer/scam-database/{}/blacklist/domains.json'}
RANDOM = 'zq7x-no-such-host-4417'


def get(url, accept='*/*', tries=4):
    for i in range(tries):
        try:
            r = urllib.request.Request(url, headers={'accept': accept, 'user-agent': 'check-lists/1.0'})
            return urllib.request.urlopen(r, timeout=40).read()
        except Exception:
            if i == tries - 1:
                raise
            time.sleep(1 + i)


def norm(x):
    x = re.sub(r'^[a-z]+://', '', x.strip().lower()).split('/')[0].split(':')[0].rstrip('.')
    return x[4:] if x.startswith('www.') else x


def load(name, ref='main'):
    j = json.loads(get(RAW + LISTS[name].format(ref)))
    return {norm(x) for x in (j['blacklist'] if isinstance(j, dict) else j)}


def covered(n, s):
    """Listed itself, or under a listed parent domain."""
    p = n.split('.')
    return any('.'.join(p[i:]) in s for i in range(len(p) - 1))


def lookup(n):
    """True: has a public IP address. False: doesn't. None: neither resolver gave a clear reply."""
    clear = False
    for base in ('https://cloudflare-dns.com/dns-query', 'https://dns.google/resolve'):
        for t in ('A', 'AAAA'):
            try:
                j = json.loads(get(f'{base}?name={urllib.parse.quote(n)}&type={t}', 'application/dns-json', 3))
            except Exception:
                continue
            clear = True
            for a in j.get('Answer', []):
                try:
                    if ipaddress.ip_address(a['data']).is_global:
                        return True
                except ValueError:
                    pass
            if j.get('Status') == 3:
                break
    return False if clear else None


def dns(names):
    names = sorted(names)
    with ThreadPoolExecutor(24) as t:
        r = dict(zip(names, t.map(lookup, names)))
        parents = sorted({n.split('.', 1)[1] for n in names if r[n]})
        wild = dict(zip(parents, t.map(lambda p: lookup(RANDOM + '.' + p), parents)))
    lab = {True: 'answers', False: 'no answer', None: 'unclear'}
    return {n: "can't tell (parent answers to any name)" if r[n] and wild[n.split('.', 1)[1]] else lab[r[n]] for n in names}


def main():
    a = argparse.ArgumentParser()
    a.add_argument('--name', default='polymarket')
    for f in ('dns', 'history', 'show'):
        a.add_argument('--' + f, action='store_true')
    a = a.parse_args()
    with ThreadPoolExecutor(3) as t:
        S = dict(zip(LISTS, t.map(load, LISTS)))
    N = {n for s in S.values() for n in s if a.name in n}
    on = {n: [k for k in S if covered(n, S[k])] for n in N}
    print(f'Addresses with "{a.name}" on at least one list: {len(N)}')
    for k in S:
        print(f'  {k}: {sum(k in v for v in on.values())}')
    print('  by number of lists:', dict(sorted(collections.Counter(map(len, on.values())).items())))
    st = dns(N) if a.dns else {}
    if a.dns:
        print('DNS:', dict(collections.Counter(st.values())))
        live = [n for n in N if st[n] == 'answers']
        print('  answering, by number of lists:', dict(sorted(collections.Counter(len(on[n]) for n in live).items())),
              '| by list:', {k: sum(k in on[n] for n in live) for k in S})
    show = N
    if a.history:
        rows = [r for r in csv.DictReader(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'snapshots.csv')))
                if r['list'] == 'MetaMask']
        with ThreadPoolExecutor(8) as t:
            snaps = list(t.map(lambda r: {n for n in load('MetaMask', r['commit']) if a.name in n}, rows))
        ever = set().union(*snaps)
        gone = {n for n in ever if not covered(n, S['MetaMask'])}
        nowhere = {n for n in gone if not any(covered(n, S[k]) for k in S)}
        print(f'MetaMask, {len(rows)} snapshots: {len(ever)} seen, {len(gone)} no longer listed, {len(nowhere)} of those on none of the three')
        if a.dns:
            g = dns(gone)
            print('  no longer listed:', dict(collections.Counter(g.values())))
            print('  on none of the three:', dict(collections.Counter(g[n] for n in nowhere)))
            show = {n for n in nowhere if g[n] == 'answers'}
    if a.show:
        print('\n'.join(n.replace('.', '[.]') for n in sorted(show)))


if __name__ == '__main__':
    main()
