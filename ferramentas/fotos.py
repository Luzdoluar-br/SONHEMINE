"""Renderização de conferência (raycast com texturas oficiais). Uso: from fotos import tirar, corte, olhar."""
import pathlib
import sys

AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))

from construcao.camera import foto, olhos  # noqa: E402


class _Vista:
    def __init__(self, blocos):
        self.blocos = blocos


def tirar(l, pasta, vistas=("frente", "ne", "so"), w=900, h=560):
    """Vistas externas: frente (do norte), nordeste e sudoeste. Devolve os caminhos."""
    pasta = pathlib.Path(pasta)
    pasta.mkdir(parents=True, exist_ok=True)
    W, D, H = l.W, l.D, l.altura()
    cx, cz = W / 2, D / 2
    r = max(W, D) * 0.9
    cfg = {
        "frente": ((cx, H * 0.9 + 2, -r * 0.55), (cx, H * 0.35, cz), 70),
        "ne": ((cx + r * 0.75, H * 1.0 + 2, -r * 0.5), (cx, H * 0.3, cz), 65),
        "so": ((cx - r * 0.7, H * 1.0 + 2, D + r * 0.5), (cx, H * 0.3, cz), 65),
        "topo": ((cx, H + max(W, D) * 0.9, cz + 1), (cx, 0, cz), 60),
    }
    saida = []
    for v in vistas:
        pos, alvo, fov = cfg[v]
        saida.append(foto(l, pos, alvo, pasta / (v + ".png"), fov=fov, w=w, h=h))
    return saida


def corte(l, pasta, y_max, nome="corte", lado="topo", w=900, h=560):
    """Vista de cima com tudo acima de y_max removido (mostra a planta de um andar)."""
    pasta = pathlib.Path(pasta)
    pasta.mkdir(parents=True, exist_ok=True)
    v = _Vista({p: b for p, b in l.blocos.items() if p[1] <= y_max})
    W, D = l.W, l.D
    cx, cz = W / 2, D / 2
    pos = (cx, y_max + max(W, D) * 0.85, cz + D * 0.35)
    return foto(v, pos, (cx, y_max - 2, cz), pasta / (nome + ".png"), fov=62, w=w, h=h)


def olhar(l, pasta, pe, direcao, nome="olhos", w=900, h=560, fov=85):
    """Vista em primeira pessoa: pe = (x, y_do_piso, z). direcao: 'norte','sul','leste','oeste' ou ângulo (0 = norte, 90 = leste)."""
    pasta = pathlib.Path(pasta)
    pasta.mkdir(parents=True, exist_ok=True)
    return olhos(l, pe, direcao, pasta / (nome + ".png"), fov=fov, w=w, h=h)


def folha(itens, destino, cols=3, w=480, h=330):
    """Folha de contato: itens = [(id, Lote), ...] -> uma imagem com a vista nordeste de cada estrutura e o ID escrito."""
    from PIL import Image, ImageDraw
    destino = pathlib.Path(destino)
    destino.parent.mkdir(parents=True, exist_ok=True)
    rows = (len(itens) + cols - 1) // cols
    img = Image.new("RGB", (cols * w, rows * h), (30, 30, 36))
    d = ImageDraw.Draw(img)
    for i, (ident, l) in enumerate(itens):
        W, D, H = l.W, l.D, l.altura()
        cx, cz = W / 2, D / 2
        r = max(W, D) * 0.95
        tmp = foto(l, (cx + r * 0.7, H * 0.9 + max(W, D) * 0.28, -r * 0.55), (cx, H * 0.28, cz), destino.with_suffix(".tmp.png"), fov=62, w=w, h=h)
        im = Image.open(tmp)
        x, y = (i % cols) * w, (i // cols) * h
        img.paste(im, (x, y))
        d.rectangle((x, y, x + 150, y + 16), fill=(0, 0, 0))
        d.text((x + 4, y + 2), ident, fill=(255, 255, 255))
    img.save(destino)
    try:
        destino.with_suffix(".tmp.png").unlink()
    except OSError:
        pass
    return destino
