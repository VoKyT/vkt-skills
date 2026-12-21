"""Une image par l'API payante de Nano Banana 3, après le vérificateur neutre (verifier-appel.py) : la seule route partagée, au lieu d'une
copie par agent (paillasse/agents/*/generer-nb3.py de kumo, 2026-12-10 et 11).
Usage : generer-nb3.py <prompt.txt> <sortie.png> <format> <classe> --genre=<gif|colline|photo|icone|habillage> --destination=LxH [--grille=CxR]
        [--fond=transparent|opaque] [image…]
  format : rapport demandé (« 3:4 », « 16:9 ») ; classe : 1K, 2K, 4K ou 8K (la planche entière) ; --destination : la zone où une image
  s'affiche, px CSS ; --grille : images de la planche (colonnes × rangées), 1x1 par défaut ; --fond : transparent par défaut, opaque
  pour une fenêtre (l'illustration entière d'une case, son ciel peint compris : animer-gif.py --reposer --fenetre la pose).
Projet Google Cloud, nom de la clé et chemin de gcloud lus dans ~/.config/maquette-par-reference/nb3.json ({"gcloud", "projet", "cle"},
hors de tout dépôt) ; la clé est lue au moment de l'appel, jamais affichée ni écrite. Fond transparent,
PNG. Écrit <sortie>.usage.json et <sortie>.job.json (classe, genre, zone, jetons, coût), imprime la durée et le coût (tarif publié : 1,50 / 7,50 / 30 $ le million). Code 3 : refusé par le
vérificateur, aucun appel."""
import base64, hashlib, json, pathlib, subprocess, sys, time, urllib.error, urllib.request

ICI = pathlib.Path(__file__).resolve().parent
CONFIG = pathlib.Path.home() / '.config/maquette-par-reference/nb3.json'


def registre(sortie):
    """Le journal du projet, comme generer-image-api.sh : ~/.local/state/maquette-par-reference/<projet>/verifications.jsonl."""
    import os
    if os.environ.get('MAQUETTE_REGISTRE'): return pathlib.Path(os.environ['MAQUETTE_REGISTRE']) / 'verifications.jsonl'
    r = subprocess.run(['git', '-C', str(sortie.parent), 'rev-parse', '--path-format=absolute', '--git-common-dir'], capture_output=True, text=True)
    projet = pathlib.Path(r.stdout.strip()).parent.name if r.returncode == 0 else pathlib.Path.cwd().name
    return pathlib.Path.home() / '.local/state/maquette-par-reference' / projet / 'verifications.jsonl'


def main(argv):
    options = {a.split('=', 1)[0]: a.split('=', 1)[1] for a in argv if a.startswith('--') and '=' in a}
    pos = [a for a in argv if not a.startswith('--')]
    if options.get('--fond', 'transparent') not in ('transparent', 'opaque'):
        print('--fond : transparent ou opaque', file=sys.stderr); return 2
    if len(pos) < 4 or '--genre' not in options or '--destination' not in options:
        print(__doc__, file=sys.stderr); return 2
    prompt, sortie, fmt, classe, *images = pos; sortie = pathlib.Path(sortie).resolve(); sortie.parent.mkdir(parents=True, exist_ok=True)
    v = subprocess.run([sys.executable, str(ICI / 'verifier-appel.py'), '--outil', 'nb3', '--genre', options['--genre'], '--destination',
                        options['--destination'], '--classe', classe, '--grille', options.get('--grille', '1x1'), '--prompt', prompt,
                        '--journal', str(registre(sortie))])
    if v.returncode != 0: return 3
    if not CONFIG.exists():
        print(f'configuration absente : {CONFIG} ({{"gcloud", "projet", "cle"}})', file=sys.stderr); return 2
    c = json.loads(CONFIG.read_text()); G = c.get('gcloud', 'gcloud')
    nom = subprocess.run([G, 'services', 'api-keys', 'list', '--project', c['projet'], '--filter', f"displayName='{c['cle']}'",
                          '--format', 'value(name)'], capture_output=True, text=True, timeout=120).stdout.split()[0]
    cle = subprocess.run([G, 'services', 'api-keys', 'get-key-string', nom, '--format', 'value(keyString)'], capture_output=True, text=True,
                         timeout=120).stdout.strip()
    entree = [{'type': 'text', 'text': open(prompt).read().rstrip('\n')}] + [
        {'type': 'image', 'mime_type': 'image/png', 'data': base64.b64encode(open(i, 'rb').read()).decode()} for i in images]
    corps = json.dumps({'model': 'gemini-nano-banana-3', 'input': entree, 'store': False, 'response_format': {
        'type': 'image', 'background': options.get('--fond', 'transparent'), 'mime_type': 'image/png', 'aspect_ratio': fmt, 'image_size': classe}}).encode()
    req = urllib.request.Request('https://generativelanguage.googleapis.com/v1beta/interactions', data=corps, method='POST',
                                 headers={'x-goog-api-key': cle, 'Api-Revision': '2026-05-20', 'Content-Type': 'application/json'})
    t = time.time()
    try: r = json.load(urllib.request.urlopen(req, timeout=900))
    except urllib.error.HTTPError as e: print(f'HTTP {e.code} : {e.read().decode()[:400]}', file=sys.stderr); return 1
    d = [c for s in r['steps'] if s.get('type') == 'model_output' for c in s['content'] if c.get('type') == 'image'][0]['data']
    sortie.write_bytes(base64.b64decode(d)); u = r['usage']; json.dump(u, open(f'{sortie}.usage.json', 'w'))
    cout = u['total_input_tokens'] * 1.5e-6 + u.get('total_thought_tokens', 0) * 7.5e-6 + u['total_output_tokens'] * 30e-6
    json.dump(dict(status='done', provider='nb3', model=r['model'], options=dict(image_size=classe, aspect_ratio=fmt), genre=options['--genre'],
                   destination=options['--destination'], grille=options.get('--grille', '1x1'), providerUsage=u, coutUsd=round(cout, 4),
                   promptSha256=hashlib.sha256(open(prompt, 'rb').read()).hexdigest(), artifact=sortie.name),
              open(sortie.with_suffix('.job.json'), 'w'), indent=1)
    print(f"{r['model']} : {sortie} en {time.time() - t:.0f} s, coût {cout:.4f} USD")
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
