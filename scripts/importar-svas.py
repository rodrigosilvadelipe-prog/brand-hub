# Importa a curadoria de SVAs (curadoria/svas.json) para public/svas/<slug>/ e gera src/data/svas.json.
# Rodar com o Python que tem PIL:  & "$env:USERPROFILE\.delipe\rembg-venv\Scripts\python.exe" -E scripts\importar-svas.py
import json, os, shutil
from PIL import Image

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CUR = json.load(open(os.path.join(RAIZ, 'curadoria', 'svas.json'), encoding='utf-8'))
DEFAULT, ROOT = CUR['fontes']
SAIDA = os.path.join(RAIZ, 'public', 'svas')
MANIFESTO = os.path.join(RAIZ, 'src', 'data', 'svas.json')

def icone(origem, destino):
    # Ajusta sem distorcer: encaixa na área 1080x1080 e completa com transparência.
    im = Image.open(origem).convert('RGBA')
    if im.size != (1080, 1080):
        e = min(1080 / im.width, 1080 / im.height)
        novo = im.resize((round(im.width * e), round(im.height * e)), Image.LANCZOS)
        tela = Image.new('RGBA', (1080, 1080), (0, 0, 0, 0))
        tela.alpha_composite(novo, ((1080 - novo.width) // 2, (1080 - novo.height) // 2))
        im = tela
    im.save(destino, optimize=True)

def logotipo_raster(origem, destino):
    im = Image.open(origem).convert('RGBA')
    if im.width > 1200:
        im = im.resize((1200, round(im.height * 1200 / im.width)), Image.LANCZOS)
    im.save(destino, optimize=True)

os.makedirs(SAIDA, exist_ok=True)
manifesto, faltando = [], []
for s in CUR['svas']:
    pasta = os.path.join(SAIDA, s['slug'])
    os.makedirs(pasta, exist_ok=True)
    item = {'slug': s['slug'], 'nome': s['nome'], 'grupo': s['grupo'], 'icones': {}, 'logotipo': {}}
    if s.get('alerta'):
        item['alerta'] = s['alerta']
    ic = s.get('icone') or {}
    for variante, arq in ic.items():
        origem = os.path.join(DEFAULT, arq)
        if not os.path.exists(origem):
            faltando.append(origem); continue
        nome = f"icone-{variante}.png" if variante != 'unico' else 'icone.png'
        icone(origem, os.path.join(pasta, nome))
        item['icones'][variante] = f"/svas/{s['slug']}/{nome}"
    lg = s.get('logotipo')
    if lg:
        origem = os.path.join(ROOT, lg)
        if not os.path.exists(origem):
            faltando.append(origem)
        elif lg.lower().endswith('.svg'):
            shutil.copyfile(origem, os.path.join(pasta, 'logotipo.svg'))
            item['logotipo']['svg'] = f"/svas/{s['slug']}/logotipo.svg"
        else:
            logotipo_raster(origem, os.path.join(pasta, 'logotipo.png'))
            item['logotipo']['png'] = f"/svas/{s['slug']}/logotipo.png"
    manifesto.append(item)

os.makedirs(os.path.dirname(MANIFESTO), exist_ok=True)
json.dump({'grupos': CUR['grupos'], 'regra_de_uso': CUR['regra_de_uso'], 'svas': manifesto, 'excluidos': CUR['excluidos']},
          open(MANIFESTO, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(f"SVAs: {len(manifesto)}; arquivos faltando: {len(faltando)}")
for f in faltando:
    print('  faltando:', f)
