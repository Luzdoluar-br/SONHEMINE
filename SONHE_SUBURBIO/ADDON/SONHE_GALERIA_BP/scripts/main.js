// SONHE Subúrbio — Galeria de Auditoria (Script API ESTÁVEL: @minecraft/server 2.0.0 e @minecraft/server-ui 2.0.0; sem APIs beta).
//
// Este pacote só existe dentro do mundo "SONHE Galeria de Auditoria". Ele:
//  1) CONSTRÓI a galeria na primeira vez que alguém entra no mundo: para cada um dos 300 lotes, cria uma área de carregamento temporária,
//     pavimenta o lote, carrega a estrutura (`structure load sonhe:<id> x y z 0_degrees`), levanta o marcador de identificação e confere o texto da
//     placa da estrutura. O progresso é gravado: se você sair no meio, ele continua de onde parou.
//  2) Dá o "Guia da Galeria" (relógio) para navegar: teleporte por categoria ou ID, lote anterior/próximo, reconstruir um lote.
//
// As estruturas vêm do pacote "SONHE Subúrbio — Biblioteca" (namespace sonhe:), que o mundo também carrega.
import { world, system, ItemStack } from "@minecraft/server";
import { ActionFormData, ModalFormData, FormCancelationReason } from "@minecraft/server-ui";
import { GY, N_LOTES, UNIDADE, CATEGORIAS, LOTES_RAW } from "./dados.js";

const NOME_ITEM = "§l§bGuia da Galeria SONHE";
const PROP_PROG = "sonhe_gal_prog";
const PROP_VERSAO = "sonhe_gal_versao";
const PROP_ITEM = "sonhe_gal_item_dado";
const PROP_IDX = "sonhe_gal_idx";
const VERSAO = 1;
const AREA = "sonhe_cons";

/** @type {{id:string,nome:string,pre:string,ux:number,uz:number,px:number,pz:number,mx:number,sx:number,w:number,h:number,d:number,linhas:string[],sid:string}[]} */
const LOTES = LOTES_RAW.map(([id, nome, pre, ux, uz, px, pz, mx, sx, w, h, d, placa]) => ({
    id, nome, pre, ux, uz, px, pz, mx, sx, w, h, d, linhas: String(placa).split("|"), sid: "sonhe:" + id.toLowerCase(),
}));
const POR_ID = new Map(LOTES.map((l, i) => [l.id, i]));
const COR = new Map(CATEGORIAS.map((c) => [c.pre, c.cor]));

let construindo = false;

/** @param {number} ticks */
function esperar(ticks) {
    return new Promise((resolve) => system.runTimeout(() => resolve(undefined), ticks));
}

function dimensao() {
    return world.getDimension("overworld");
}

function aviso(texto) {
    world.sendMessage("§b[Galeria]§r " + texto);
}

function barra(texto) {
    for (const p of world.getAllPlayers()) p.onScreenDisplay.setActionBar(texto);
}

function cmd(dim, c) {
    try {
        return dim.runCommand(c).successCount > 0;
    } catch (_) {
        return false;
    }
}

async function aguardarCarga(dim, pontos, maxTicks) {
    for (let t = 0; t < maxTicks; t += 5) {
        let ok = true;
        for (const [x, y, z] of pontos) {
            let b;
            try {
                b = dim.getBlock({ x, y, z });
            } catch (_) {
                b = undefined;
            }
            if (!b) {
                ok = false;
                break;
            }
        }
        if (ok) return true;
        await esperar(5);
    }
    return false;
}

// ------------------------------------------------------------------------------------------------ construção
/** Constrói (ou reconstrói) um lote. Devolve texto de problema ou "" se deu certo. */
async function construirLote(i) {
    const l = LOTES[i];
    const dim = dimensao();
    const x1 = l.ux, z1 = l.uz, x2 = l.ux + UNIDADE - 1, z2 = l.uz + UNIDADE - 1;
    cmd(dim, `tickingarea remove ${AREA}`);
    if (!cmd(dim, `tickingarea add ${x1} ${GY} ${z1} ${x2} ${GY} ${z2} ${AREA}`)) {
        return "não consegui criar a área de carregamento";
    }
    try {
        const pontos = [[x1, GY, z1], [x2, GY, z1], [x1, GY, z2], [x2, GY, z2], [(x1 + x2) >> 1, GY, (z1 + z2) >> 1]];
        let ok = await aguardarCarga(dim, pontos, 400);
        if (!ok) {
            // plano B: leva um jogador até lá para forçar o carregamento
            const p = world.getAllPlayers()[0];
            if (p) {
                p.teleport({ x: (x1 + x2) / 2, y: GY + 2, z: (z1 + z2) / 2 });
                ok = await aguardarCarga(dim, pontos, 600);
            }
        }
        if (!ok) return "a área não carregou";
        const cor = COR.get(l.pre) ?? "white";
        const lx = l.ux + 4, lz = l.uz + 4, lado = UNIDADE - 8;
        // rua, lote e borda colorida
        cmd(dim, `fill ${x1} ${GY} ${z1} ${x2} ${GY} ${z2} minecraft:gray_concrete`);
        cmd(dim, `fill ${lx} ${GY} ${lz} ${lx + lado - 1} ${GY} ${lz + lado - 1} minecraft:grass_block`);
        cmd(dim, `fill ${lx} ${GY} ${lz} ${lx + lado - 1} ${GY} ${lz} minecraft:${cor}_concrete`);
        cmd(dim, `fill ${lx} ${GY} ${lz + lado - 1} ${lx + lado - 1} ${GY} ${lz + lado - 1} minecraft:${cor}_concrete`);
        cmd(dim, `fill ${lx} ${GY} ${lz} ${lx} ${GY} ${lz + lado - 1} minecraft:${cor}_concrete`);
        cmd(dim, `fill ${lx + lado - 1} ${GY} ${lz} ${lx + lado - 1} ${GY} ${lz + lado - 1} minecraft:${cor}_concrete`);
        // limpa o espaço acima do lote (reconstrução) em fatias de 10 camadas (limite do fill)
        for (let y = GY + 1; y < GY + 41; y += 10) cmd(dim, `fill ${lx} ${y} ${lz} ${lx + lado - 1} ${y + 9} ${lz + lado - 1} minecraft:air`);
        // a estrutura
        if (!cmd(dim, `structure load ${l.sid} ${l.px} ${GY} ${l.pz} 0_degrees`)) {
            return "o comando structure load falhou (a biblioteca de estruturas está ativa neste mundo?)";
        }
        // marcador de identificação na rua, junto à calçada do lote: dois pilares coloridos e a placa virada para o norte
        const mz = l.uz + 3;
        for (const dx of [-3, 3]) {
            cmd(dim, `fill ${l.mx + dx} ${GY + 1} ${mz} ${l.mx + dx} ${GY + 8} ${mz} minecraft:${cor}_concrete`);
            cmd(dim, `setblock ${l.mx + dx} ${GY + 9} ${mz} minecraft:sea_lantern`);
        }
        cmd(dim, `setblock ${l.mx} ${GY + 1} ${mz} minecraft:standing_sign ["ground_sign_direction"=8]`);
        await esperar(2);
        const texto = l.linhas.join("\n");
        escreverPlaca(dim, { x: l.mx, y: GY + 1, z: mz }, texto, false);
        // confere/corrige a placa da própria estrutura (texto vem da ficha)
        escreverPlaca(dim, { x: l.px + l.sx, y: GY + 1, z: l.pz }, texto, true);
        return "";
    } finally {
        cmd(dim, `tickingarea remove ${AREA}`);
    }
}

/** Escreve o texto numa placa; se `soSeDiferente`, só mexe quando o texto gravado difere do esperado. */
function escreverPlaca(dim, pos, texto, soSeDiferente) {
    try {
        const b = dim.getBlock(pos);
        const sinal = b && b.getComponent("minecraft:sign");
        if (!sinal) return false;
        if (soSeDiferente) {
            const atual = sinal.getText();
            if (typeof atual === "string" && atual.replace(/\n+$/, "") === texto) return true;
        }
        sinal.setText(texto);
        return true;
    } catch (_) {
        return false;
    }
}

async function construirTudo(inicio) {
    if (construindo) return;
    construindo = true;
    try {
        const dim = dimensao();
        if (inicio === 0) {
            cmd(dim, "gamerule dodaylightcycle false");
            cmd(dim, "gamerule doweathercycle false");
            cmd(dim, "gamerule domobspawning false");
            cmd(dim, "gamerule mobgriefing false");
            cmd(dim, "time set 6000");
            cmd(dim, "weather clear");
        }
        aviso(`Construindo a galeria: ${N_LOTES - inicio} lotes. Pode andar pelo mundo, mas fique por perto; leva alguns minutos.`);
        const problemas = [];
        for (let i = inicio; i < N_LOTES; i++) {
            let r = "";
            for (let t = 0; t < 3; t++) {
                r = await construirLote(i);
                if (!r) break;
                await esperar(20);
            }
            if (r) problemas.push(`${LOTES[i].id}: ${r}`);
            world.setDynamicProperty(PROP_PROG, i + 1);
            if (i % 5 === 0 || i === N_LOTES - 1) barra(`§bConstruindo a galeria §f${i + 1}/${N_LOTES}`);
        }
        world.setDynamicProperty(PROP_VERSAO, VERSAO);
        if (problemas.length) {
            aviso(`§cConcluí com ${problemas.length} problema(s). Primeiros: ${problemas.slice(0, 3).join(" | ")}. Use o Guia > Reconstruir lote.`);
        } else {
            aviso("§aGaleria pronta! Toque no relógio (Guia da Galeria) para ir aos lotes.");
        }
    } finally {
        construindo = false;
    }
}

// ------------------------------------------------------------------------------------------------ navegação
function irAoLote(jogador, i) {
    const l = LOTES[i];
    jogador.teleport({ x: l.mx + 0.5, y: GY + 1, z: l.uz + 1.5 }, { rotation: { x: 10, y: 0 } });
    jogador.setDynamicProperty(PROP_IDX, i);
    jogador.onScreenDisplay.setActionBar(`§b${l.id}§r · ${l.nome} (${i + 1}/${N_LOTES})`);
}

async function mostrar(jogador, form) {
    for (let k = 0; k < 60; k++) {
        const r = await form.show(jogador);
        if (r.canceled && r.cancelationReason === FormCancelationReason.UserBusy) {
            await esperar(10);
            continue;
        }
        return r;
    }
    return { canceled: true };
}

async function menu(jogador) {
    for (;;) {
        const idx = Number(jogador.getDynamicProperty(PROP_IDX) ?? 0);
        const prog = Number(world.getDynamicProperty(PROP_PROG) ?? 0);
        const f = new ActionFormData().title("§l§bSONHE · Guia da Galeria")
            .body(`Lote atual: §l${LOTES[idx].id}§r (${idx + 1}/${N_LOTES}).\n${prog >= N_LOTES ? "§aGaleria construída." : `§eConstrução: ${prog}/${N_LOTES} lotes${construindo ? " (em andamento)" : ""}.`}\nFrente de toda estrutura: NORTE. Ande pela rua ao norte do lote.`)
            .button("Lote seguinte ▶")
            .button("◀ Lote anterior");
        CATEGORIAS.forEach((c) => f.button(`${c.nome} (${c.n})`));
        f.button("Ir para um ID...");
        f.button("Reconstruir o lote atual");
        f.button(prog >= N_LOTES ? "Reconstruir TODA a galeria" : "Continuar a construção");
        const r = await mostrar(jogador, f);
        if (r.canceled) return;
        const s = r.selection;
        const nc = CATEGORIAS.length;
        if (s === 0) { irAoLote(jogador, Math.min(N_LOTES - 1, idx + 1)); return; }
        if (s === 1) { irAoLote(jogador, Math.max(0, idx - 1)); return; }
        if (s < 2 + nc) { if (await menuCategoria(jogador, CATEGORIAS[s - 2])) return; continue; }
        if (s === 2 + nc) { if (await menuIr(jogador)) return; continue; }
        if (s === 3 + nc) {
            aviso(`Reconstruindo ${LOTES[idx].id}...`);
            const res = await construirLote(idx);
            aviso(res ? `§c${LOTES[idx].id}: ${res}` : `§a${LOTES[idx].id} reconstruído.`);
            return;
        }
        if (s === 4 + nc) {
            if (!construindo) system.run(() => construirTudo(prog >= N_LOTES ? 0 : prog));
            else aviso("A construção já está em andamento.");
            return;
        }
    }
}

async function menuCategoria(jogador, cat) {
    /** @type {{l: (typeof LOTES)[number], i: number}[]} */
    const ids = [];
    LOTES.forEach((l, i) => { if (l.pre === cat.pre) ids.push({ l, i }); });
    const f = new ActionFormData().title(`§l${cat.nome}`).body(`${ids.length} lotes. Toque para ir até o lote.`);
    ids.forEach(({ l }) => f.button(`${l.id}\n§8${l.nome.slice(0, 34)}`));
    f.button("Voltar");
    const r = await mostrar(jogador, f);
    if (r.canceled || r.selection >= ids.length) return false;
    irAoLote(jogador, ids[r.selection].i);
    return true;
}

async function menuIr(jogador) {
    const r = await mostrar(jogador, new ModalFormData().title("Ir para um lote").textField("Identificador", "HOUSE_001"));
    if (r.canceled || !r.formValues) return false;
    const id = String(r.formValues[0] ?? "").trim().toUpperCase();
    const i = POR_ID.get(id);
    if (i === undefined) {
        jogador.sendMessage(`§c[Galeria] ID não encontrado: ${id}`);
        return false;
    }
    irAoLote(jogador, i);
    return true;
}

// ------------------------------------------------------------------------------------------------ eventos
function darItem(jogador) {
    try {
        const item = new ItemStack("minecraft:clock", 1);
        item.nameTag = NOME_ITEM;
        item.setLore(["§7Toque para abrir o guia da galeria:", "§7teleporte aos 300 lotes."]);
        const inv = jogador.getComponent("minecraft:inventory");
        if (inv && inv.container) inv.container.addItem(item);
    } catch (_) {
        jogador.sendMessage("§c[Galeria] Não consegui dar o item. Use /scriptevent sonhe_gal:menu");
    }
}

world.afterEvents.playerSpawn.subscribe((ev) => {
    if (!ev.initialSpawn) return;
    const p = ev.player;
    system.runTimeout(() => {
        if (p.getDynamicProperty(PROP_ITEM) !== true) {
            darItem(p);
            p.setDynamicProperty(PROP_ITEM, true);
        }
        const prog = Number(world.getDynamicProperty(PROP_PROG) ?? 0);
        if (prog < N_LOTES && !construindo) construirTudo(prog);
        else if (prog >= N_LOTES) p.sendMessage("§b[Galeria]§r Toque no relógio (Guia da Galeria) para ir aos lotes.");
    }, 100);
});

world.afterEvents.itemUse.subscribe((ev) => {
    const it = ev.itemStack;
    if (it && it.typeId === "minecraft:clock" && it.nameTag === NOME_ITEM) system.run(() => menu(ev.source));
});

system.afterEvents.scriptEventReceive.subscribe((ev) => {
    const quem = ev.sourceEntity;
    if (ev.id === "sonhe_gal:menu" && quem && quem.typeId === "minecraft:player") system.run(() => menu(/** @type {import("@minecraft/server").Player} */ (quem)));
    if (ev.id === "sonhe_gal:ir" && quem && quem.typeId === "minecraft:player") {
        const i = POR_ID.get(String(ev.message).trim().toUpperCase());
        if (i !== undefined) irAoLote(/** @type {import("@minecraft/server").Player} */ (quem), i);
    }
    if (ev.id === "sonhe_gal:construir") system.run(() => construirTudo(Number(world.getDynamicProperty(PROP_PROG) ?? 0)));
});
