"""Mesure si des juges neufs s'accordent, et rend la note de la majorité.

    python3 accord.py <dossier> <préfixe>      lit <préfixe>-1.json, -2, -3 : listes de {"ecran", "note", "reponses"}
"""
import glob, json, statistics as st, sys


def lire(dossier, prefixe):
    return [{e['ecran']: e for e in json.load(open(f))} for f in sorted(glob.glob(f'{dossier}/{prefixe}-[0-9]*.json'))]


def bilan(juges):
    """Écart moyen entre deux juges, plus grand écart, notes de la majorité et questions qui partagent les juges."""
    ecrans, ecarts, pires, notes, partages, seuls, total = sorted(juges[0]), [], [], {}, {}, 0, 0
    for e in ecrans:
        n = [j[e]['note'] for j in juges]
        ecarts += [abs(a - b) for i, a in enumerate(n) for b in n[i + 1:]]; pires.append(max(n) - min(n))
        if 'reponses' not in juges[0][e]: notes[e] = (n, st.median(n), []); continue
        n, non = [], []
        for j in juges: n.append(sum(r['oui'] for r in j[e]['reponses']))
        for q in range(1, 11):
            v = [next(r['oui'] for r in j[e]['reponses'] if r['n'] == q) for j in juges]; total += 1
            if len(set(v)) > 1: partages.setdefault(q, []).append(e); seuls += 1
            if sum(v) * 2 < len(v): non.append(q)
        note = 10 - len(non)
        if juges[0][e].get('role') == 'ux' and 5 in non: note = min(note, 7)  # trop de choix : écran refusé (grille-application.md)
        notes[e] = (n, note, non)
    return dict(ecart=round(st.mean(ecarts), 2), pire=max(pires), notes=notes, partages=dict(sorted(partages.items())), unanimes=f'{total - seuls}/{total}')


if __name__ == '__main__':
    if len(sys.argv) != 3: sys.exit(__doc__)
    b = bilan(lire(*sys.argv[1:]))
    print(sys.argv[2], '| écart moyen', b['ecart'], '| pire', b['pire'], '| réponses unanimes', b['unanimes'])
    for e, (n, m, non) in b['notes'].items(): print(' ', e, n, '->', m, 'non :', non)
    print('  questions partagées :', b['partages'])
