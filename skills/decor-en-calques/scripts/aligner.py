"""Pose un groupe traduit (régénéré par Codex, texte dans l'autre langue) sur la boîte de son calque d'origine.
Le groupe traduit est détouré comme les autres (BiRefNet), puis son îlot retiré : le clair (commun.clair) relié au bas ou à un côté
du groupe visible ; Codex le redessine, le calque d'origine l'a laissé au fond (sinon l'îlot saute avec le groupe, qui rapetisse pour
le faire tenir : pancarte anglaise de Recrutez, 2026-11-20). Il est ensuite mis à l'échelle de la boîte, posé en bas et centré.
Usage : aligner.py <calque d'origine.png> <image traduite.png> <sortie.png>
Lancer : uv run -q --with "rembg[gpu]==2.0.67" --with "onnxruntime-gpu[cuda,cudnn]==1.32.0" --with Pillow --with numpy --with scipy python aligner.py …"""
import sys, numpy as np
from PIL import Image
import commun   # avant carte et rembg : commun se relance par le registre des pics (creneau/inscrire.py), rien chargé pour rien
import carte; from rembg import remove
from scipy import ndimage as nd
fr, tr, sortie = sys.argv[1:4]
F = Image.open(fr); T = Image.open(tr).convert('RGB')
brut = Image.open(tr)
if brut.mode == 'RGBA' and (np.asarray(brut)[..., 3] < 250).mean() > 0.05: a = np.asarray(brut)[..., 3]   # déjà détouré (Codex) : son alpha garde les traits d'expression
else: a = np.asarray(remove(T, session=carte.session('birefnet-general-lite'), only_mask=True))
a = a.copy(); ys, xs = np.nonzero(a > 10); sl = (slice(ys.min(), ys.max() + 1), slice(xs.min(), xs.max() + 1))
hsv = np.asarray(T.convert('HSV')).astype(float)[sl] / 255; lab, n = nd.label(commun.clair_hsv(hsv) & (a[sl] > 10))
bords = np.unique(np.concatenate([lab[-3:].ravel(), lab[:, :3].ravel(), lab[:, -3:].ravel()])); ilot = np.isin(lab, bords[bords > 0])
a[sl][ilot] = 0; print(f'îlot retiré : {int(ilot.sum())} px')
ys, xs = np.nonzero(a > 10); G = Image.fromarray(np.dstack([np.asarray(T), a])[ys.min():ys.max() + 1, xs.min():xs.max() + 1], 'RGBA')
af = np.asarray(F)[..., 3] > 10; ys, xs = np.nonzero(af); x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
sc = min((x1 - x0) / G.width, (y1 - y0) / G.height); G = G.resize((round(G.width * sc), round(G.height * sc)), Image.LANCZOS)
out = Image.new('RGBA', F.size, (0, 0, 0, 0)); out.paste(G, (x0 + (x1 - x0 - G.width) // 2, y1 - G.height), G); out.save(sortie)
print(sortie, 'posé sur', F.size)
