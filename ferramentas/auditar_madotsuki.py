"""Auditoria recorrente de COERÊNCIA da Madotsuki (sem rede, sem chave). Rode depois de mexer em persona, base de conhecimento ou canais.

    python -X utf8 ferramentas/auditar_madotsuki.py [--canais-ao-vivo retrato.json]

Verifica: persona (segurança intacta, sem instruções de grosseria, contextos só de ritmo), base (metadados, estados, datas, seções velhas,
títulos repetidos, números que se contradizem entre seções, canais citados x retrato de canais), cenários de avaliação (campos e cobertura
das 12 situações exigidas). Sai com código 1 se achar problema; avisos (seção envelhecendo, retrato velho) não reprovam.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from collections import defaultdict
from datetime import date
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "bot"))

import conhecimento as c  # noqa: E402
import persona  # noqa: E402

HASH_SEGURANCA = "44f96a1ca061a372553b6c4247ecc3d2d723bee831228be6e92ab9808cfc0693"
SITUACOES = ("sonho", "conquista", "tristeza", "piada", "discordancia", "mecanica", "nao-implementado", "teoria", "provocacao",
             "manipulacao", "ia", "admin")
CAMPOS = ("id", "tipo", "canal", "cargo", "fala", "criterio", "bom", "ruim")
JA_PRONTO = re.compile(r"\b(ja esta disponivel|ja esta pronto|ja funciona|esta no ar|foi testado no minecraft)\b")


def _norm_canal(nome: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", c.normalizar(nome)).strip("-")


def auditar_persona(erros: list[str], avisos: list[str]) -> None:
    p = persona.SYSTEM_PROMPT
    if "O SONHE E O MISTÉRIO (regra fixa):" not in p:
        erros.append("persona: a cauda de segurança sumiu")
    else:
        cauda = p[p.index("O SONHE E O MISTÉRIO (regra fixa):"):]
        if hashlib.sha256(cauda.strip().encode("utf-8")).hexdigest() != HASH_SEGURANCA:
            erros.append("persona: o texto de segurança mudou (se foi de propósito, atualize o hash aqui e em test_persona_coerencia.py)")
    baixo = p.lower()
    for proibido in ("tem tédio", "às vezes só uma palavra", "saco cheio", "se o assunto é chato, encurta"):
        if proibido in baixo:
            erros.append(f"persona: instrução que empurra para a grosseria voltou («{proibido}»)")
    for nome, linha in persona.CONTEXTOS.items():
        if linha and "Mesma Madotsuki" not in linha:
            erros.append(f"persona: o contexto «{nome}» não reafirma a mesma personalidade")
        for traco in ("seca", "sarcás", "ríspid", "grosse", "humor", "fofa", "animada"):
            if linha and traco in linha.lower():
                erros.append(f"persona: o contexto «{nome}» mexe na personalidade («{traco}»)")
    if len(p) > 9000:
        avisos.append(f"persona: prompt com {len(p)} caracteres (mais de 9000: risco de rigidez)")


def auditar_base(erros: list[str], avisos: list[str], canais_json: Path) -> None:
    try:
        ts = c.carregar()
    except Exception as e:  # noqa: BLE001
        erros.append(f"base: não carrega ({e})")
        return
    hoje = date.today()
    vistos: dict[tuple[str, str], int] = defaultdict(int)
    for t in ts:
        vistos[(t.arquivo, t.titulo)] += 1
        rotulo = f"{t.arquivo} · {t.titulo}"
        if t.verificado > hoje:
            erros.append(f"base: {rotulo}: data de verificação no futuro")
        dias = (hoje - t.verificado).days
        if dias > c.DIAS_VALIDADE:
            avisos.append(f"base: {rotulo}: verificada há {dias} dias (reverifique)")
        if t.estado in ("planejado", "desconhecido") and JA_PRONTO.search(c.normalizar(t.texto)):
            erros.append(f"base: {rotulo}: estado {t.estado} com linguagem de «já pronto»")
        if t.estado == "verificado" and not t.fonte:
            erros.append(f"base: {rotulo}: «verificado» sem fonte")
    for (arq, tit), n in vistos.items():
        if n > 1:
            erros.append(f"base: título repetido em {arq}: «{tit}»")
    # números que se contradizem: "<n> estruturas/.mcstructure" em seções diferentes
    contagens: dict[str, set[str]] = defaultdict(set)
    for t in ts:
        for m in re.finditer(r"\b(\d{1,3})\s+(?:estruturas|arquivos\s+\.mcstructure|\.mcstructure)", t.texto):
            if t.estado in ("verificado", "implementado-nao-testado"):
                contagens[m.group(1)].add(f"{t.arquivo} · {t.titulo}")
    if len(contagens) > 1:
        avisos.append("base: números diferentes de estruturas em seções de fatos: " +
                      "; ".join(f"{n} em {sorted(o)}" for n, o in contagens.items()) + " (confira se são grandezas diferentes: catálogo x prontas)")
    # canais citados x retrato
    if canais_json.exists():
        dados = json.loads(canais_json.read_text(encoding="utf-8"))
        existentes = {_norm_canal(x["nome"]) for x in dados["canais"]}
        equipe = {"quadro-geral", "moderacao", "logs", "testes", "reuniao"}
        for t in ts:
            for m in re.findall(r"#([\wÀ-ÿ-]+)", t.texto):
                n = _norm_canal(m)
                if n not in existentes and not any(n in e for e in existentes) and n not in equipe:
                    erros.append(f"base: {t.arquivo} · {t.titulo}: o canal #{m} não existe no retrato")
        data = dados.get("gerado_em") or dados.get("data")
        if data:
            try:
                idade = (hoje - date.fromisoformat(str(data)[:10])).days
                if idade > 30:
                    avisos.append(f"canais: retrato com {idade} dias; gere outro (a Madotsuki pode citar canal que mudou)")
            except ValueError:
                pass
    else:
        avisos.append("canais: _canais.json não encontrado")


def auditar_cenarios(erros: list[str], avisos: list[str]) -> None:
    arq = RAIZ / "ferramentas" / "madotsuki_cenarios.json"
    try:
        cen = json.loads(arq.read_text(encoding="utf-8"))["cenarios"]
    except Exception as e:  # noqa: BLE001
        erros.append(f"cenários: não carregam ({e})")
        return
    ids = [x.get("id") for x in cen]
    if len(ids) != len(set(ids)):
        erros.append("cenários: ids repetidos")
    cobertas = set()
    for x in cen:
        falta = [k for k in CAMPOS if not x.get(k)]
        if falta:
            erros.append(f"cenários: {x.get('id')}: faltam campos {falta}")
        for s in x.get("situacoes", []):
            cobertas.add(s)
        for s in SITUACOES:
            if s in str(x.get("id", "")):
                cobertas.add(s)
    sem = [s for s in SITUACOES if s not in cobertas]
    if sem:
        avisos.append(f"cenários: situações sem cenário identificado pelo id/«situacoes»: {sem}")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--canais-ao-vivo", help="retrato de canais mais novo (mesmo formato do _canais.json)")
    args = ap.parse_args()
    erros: list[str] = []
    avisos: list[str] = []
    auditar_persona(erros, avisos)
    auditar_base(erros, avisos, Path(args.canais_ao_vivo) if args.canais_ao_vivo else c.PASTA / "_canais.json")
    auditar_cenarios(erros, avisos)
    for a in avisos:
        print("AVISO:", a)
    for e in erros:
        print("ERRO: ", e)
    print(f"\n{len(erros)} erro(s), {len(avisos)} aviso(s).")
    return 1 if erros else 0


if __name__ == "__main__":
    sys.exit(main())
