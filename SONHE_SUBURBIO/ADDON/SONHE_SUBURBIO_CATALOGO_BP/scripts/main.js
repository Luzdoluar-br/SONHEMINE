// SONHE Subúrbio — Catálogo (Script API ESTÁVEL: @minecraft/server 2.0.0 e @minecraft/server-ui 2.0.0; sem APIs beta/experimentais).
//
// O que faz: dá ao jogador uma bússola "Catálogo SONHE" que abre um menu com as 300 estruturas, e coloca a estrutura escolhida com
// `/structure load sonhe:<id> x y z 0_degrees` (o mesmo comando documentado no manual). Nada aqui é necessário para usar as estruturas:
// elas continuam disponíveis por comando e por função (/function sonhe/house_001) mesmo sem este pacote.
//
// Regra de orientação: toda estrutura é carregada com 0_degrees. A FRENTE é o NORTE; o canto noroeste fica nas coordenadas dadas.
import { world, system, ItemStack } from "@minecraft/server";
import { ActionFormData, MessageFormData, ModalFormData, FormCancelationReason } from "@minecraft/server-ui";
import { CATEGORIAS, ESTRUTURAS_RAW } from "./dados.js";

const NOME_ITEM = "§l§6Catálogo SONHE";
const PROP_ITEM = "sonhe_cat_item_dado";
const PROP_SEM_PLACA = "sonhe_cat_sem_placa";
const PROP_ULTIMA = "sonhe_cat_ultima";
const PAGINA = 40;

/** @type {{id:string,nome:string,pre:string,w:number,h:number,d:number,sx:number,uso:string,resumo:string,sid:string}[]} */
const ESTRUTURAS = ESTRUTURAS_RAW.map(([id, nome, pre, w, h, d, sx, uso, resumo]) => ({
    id, nome, pre, w, h, d, sx, uso, resumo, sid: "sonhe:" + id.toLowerCase(),
}));
const POR_ID = new Map(ESTRUTURAS.map((e) => [e.id, e]));

/** @param {number} ticks */
function esperar(ticks) {
    return new Promise((resolve) => system.runTimeout(() => resolve(undefined), ticks));
}

/** Mostra um formulário e tenta de novo enquanto o jogador está com outra tela aberta (ex.: chat). */
async function mostrar(jogador, form) {
    for (let i = 0; i < 60; i++) {
        const r = await form.show(jogador);
        if (r.canceled && r.cancelationReason === FormCancelationReason.UserBusy) {
            await esperar(10);
            continue;
        }
        return r;
    }
    return { canceled: true };
}

function semAcento(t) {
    return String(t).normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase();
}

function aviso(jogador, texto) {
    jogador.sendMessage("§6[SONHE]§r " + texto);
}

// ------------------------------------------------------------------------------------------------ colocação
/**
 * Coloca uma estrutura. modo "frente": canto noroeste a 3 blocos ao sul do jogador, centralizada nele (o jogador fica de frente para a fachada,
 * que olha para o norte). modo "aqui": o canto noroeste fica nos pés do jogador.
 */
function colocar(jogador, e, modo) {
    const loc = jogador.location;
    const y = Math.floor(loc.y) - 1; // a camada y=0 da estrutura substitui o bloco de superfície onde o jogador pisa
    const x = modo === "frente" ? Math.floor(loc.x - e.w / 2) : Math.floor(loc.x);
    const z = modo === "frente" ? Math.floor(loc.z) + 3 : Math.floor(loc.z);
    const x2 = x + e.w - 1, y2 = y + e.h - 1, z2 = z + e.d - 1;
    const dim = jogador.dimension;
    try {
        dim.runCommand(`structure save sonhe_desfazer ${x} ${y} ${z} ${x2} ${y2} ${z2} memory`);
    } catch (_) {
        /* sem desfazer */
    }
    let ok = false;
    try {
        const r = dim.runCommand(`structure load ${e.sid} ${x} ${y} ${z} 0_degrees`);
        ok = r.successCount > 0;
    } catch (err) {
        ok = false;
    }
    if (!ok) {
        aviso(jogador, `§cNão consegui colocar ${e.id}. Provavelmente a área ainda não carregou: espere uns segundos, ande um pouco e tente de novo.`);
        return false;
    }
    if (jogador.getDynamicProperty(PROP_SEM_PLACA) === true) {
        try {
            dim.runCommand(`setblock ${x + e.sx} ${y + 1} ${z} air`);
        } catch (_) {
            /* placa já removida */
        }
    }
    jogador.setDynamicProperty(PROP_ULTIMA, JSON.stringify({ x, y, z, w: e.w, h: e.h, d: e.d, id: e.id }));
    aviso(jogador, `§a${e.id}§r colocada: x ${x} a ${x2}, y ${y} a ${y2}, z ${z} a ${z2}. Frente (fachada) para o NORTE.`);
    return true;
}

function desfazer(jogador) {
    const bruto = jogador.getDynamicProperty(PROP_ULTIMA);
    if (typeof bruto !== "string") {
        aviso(jogador, "Nada para desfazer.");
        return;
    }
    const u = JSON.parse(bruto);
    try {
        const r = jogador.dimension.runCommand(`structure load sonhe_desfazer ${u.x} ${u.y} ${u.z} 0_degrees`);
        aviso(jogador, r.successCount > 0 ? `Colocação de ${u.id} desfeita.` : "§cNão consegui desfazer (o jogo só guarda a última colocação até reiniciar).");
    } catch (_) {
        aviso(jogador, "§cNão consegui desfazer (o jogo só guarda a última colocação até reiniciar).");
    }
}

// ------------------------------------------------------------------------------------------------ menus
async function menuPrincipal(jogador) {
    for (;;) {
        const semPlaca = jogador.getDynamicProperty(PROP_SEM_PLACA) === true;
        const f = new ActionFormData()
            .title("§l§6SONHE · Subúrbio")
            .body(`${ESTRUTURAS.length} estruturas, todas com a FRENTE para o NORTE.\nEscolha uma categoria, procure por nome ou ID, ou desfaça a última colocação.\n\nPlaca de identificação: ${semPlaca ? "§cremovida ao colocar" : "§amantida"}`);
        CATEGORIAS.forEach((c) => f.button(`${c.nome} (${c.n})`));
        f.button("§l🔎 Procurar por ID ou nome");
        f.button(semPlaca ? "Manter a placa ao colocar" : "Remover a placa ao colocar");
        f.button("Desfazer a última colocação");
        f.button("Como usar");
        const r = await mostrar(jogador, f);
        if (r.canceled) return;
        const i = r.selection;
        if (i < CATEGORIAS.length) {
            await menuCategoria(jogador, CATEGORIAS[i], 0);
        } else if (i === CATEGORIAS.length) {
            await menuProcurar(jogador);
        } else if (i === CATEGORIAS.length + 1) {
            jogador.setDynamicProperty(PROP_SEM_PLACA, !semPlaca);
        } else if (i === CATEGORIAS.length + 2) {
            desfazer(jogador);
            return;
        } else {
            await mostrar(jogador, new MessageFormData().title("Como usar").body(
                "1. Fique no chão, num lugar livre e plano.\n2. Escolha a estrutura e toque em §lColocar à minha frente§r: ela aparece 3 blocos ao sul de você, de frente para o norte.\n3. §lColocar aqui§r põe o canto noroeste nos seus pés.\n\nA estrutura substitui tudo na caixa dela (inclusive o ar). A camada de terreno (y=0) substitui o chão onde você pisa. Use §lDesfazer§r logo em seguida se errar.\n\nComandos (precisam de cheats): /structure load sonhe:house_001 ~ ~-1 ~ 0_degrees  ·  /function sonhe/house_001  ·  /scriptevent sonhe:catalogo",
            ).button1("Voltar").button2("Fechar"));
        }
    }
}

async function menuCategoria(jogador, cat, pagina) {
    const lista = ESTRUTURAS.filter((e) => e.pre === cat.pre);
    for (;;) {
        const ini = pagina * PAGINA;
        const fatia = lista.slice(ini, ini + PAGINA);
        const f = new ActionFormData().title(`§l${cat.nome}`).body(`${lista.length} estruturas · página ${pagina + 1} de ${Math.ceil(lista.length / PAGINA)}`);
        fatia.forEach((e) => f.button(`${e.id}\n§8${e.nome.slice(0, 34)}`));
        const temAnt = pagina > 0, temProx = ini + PAGINA < lista.length;
        if (temAnt) f.button("◀ Página anterior");
        if (temProx) f.button("Próxima página ▶");
        f.button("Voltar");
        const r = await mostrar(jogador, f);
        if (r.canceled) return;
        let i = r.selection;
        if (i < fatia.length) {
            const res = await menuEstrutura(jogador, fatia[i]);
            if (res === "fechar") return;
            continue;
        }
        i -= fatia.length;
        if (temAnt) {
            if (i === 0) { pagina--; continue; }
            i--;
        }
        if (temProx) {
            if (i === 0) { pagina++; continue; }
            i--;
        }
        return;
    }
}

async function menuEstrutura(jogador, e) {
    const f = new ActionFormData()
        .title(`§l${e.id}`)
        .body(`§l${e.nome}§r\n${e.uso} · ${e.w} (leste-oeste) × ${e.h} (altura) × ${e.d} (norte-sul)\n\n${e.resumo}\n\n§7Frente: NORTE. Origem: canto noroeste.`)
        .button("§aColocar à minha frente")
        .button("Colocar aqui (canto noroeste nos meus pés)")
        .button("Voltar")
        .button("Fechar");
    const r = await mostrar(jogador, f);
    if (r.canceled || r.selection === 3) return "fechar";
    if (r.selection === 0) colocar(jogador, e, "frente");
    if (r.selection === 1) colocar(jogador, e, "aqui");
    return r.selection === 2 ? "voltar" : "fechar";
}

async function menuProcurar(jogador) {
    const f = new ModalFormData().title("Procurar").textField("ID (ex.: HOUSE_001) ou parte do nome", "HOUSE_001 / padaria / praça");
    const r = await mostrar(jogador, f);
    if (r.canceled || !r.formValues) return;
    const q = semAcento(String(r.formValues[0] ?? "").trim());
    if (!q) return;
    const exato = POR_ID.get(String(r.formValues[0]).trim().toUpperCase());
    if (exato) {
        await menuEstrutura(jogador, exato);
        return;
    }
    const achadas = ESTRUTURAS.filter((e) => semAcento(e.id + " " + e.nome + " " + e.resumo).includes(q)).slice(0, 40);
    if (achadas.length === 0) {
        aviso(jogador, `Nada encontrado para "${q}".`);
        return;
    }
    const lf = new ActionFormData().title(`${achadas.length} resultado(s)`);
    achadas.forEach((e) => lf.button(`${e.id}\n§8${e.nome.slice(0, 34)}`));
    lf.button("Voltar");
    const lr = await mostrar(jogador, lf);
    if (lr.canceled || lr.selection >= achadas.length) return;
    await menuEstrutura(jogador, achadas[lr.selection]);
}

// ------------------------------------------------------------------------------------------------ item e eventos
function criarItem() {
    const item = new ItemStack("minecraft:compass", 1);
    item.nameTag = NOME_ITEM;
    item.setLore(["§7Toque para abrir o catálogo", "§7das 300 estruturas do Subúrbio."]);
    return item;
}

function darItem(jogador) {
    try {
        const inv = jogador.getComponent("minecraft:inventory");
        if (inv && inv.container) inv.container.addItem(criarItem());
    } catch (_) {
        aviso(jogador, "Não consegui colocar o item no inventário. Use /scriptevent sonhe:catalogo para abrir o menu.");
    }
}

world.afterEvents.playerSpawn.subscribe((ev) => {
    if (!ev.initialSpawn) return;
    const p = ev.player;
    system.runTimeout(() => {
        if (p.getDynamicProperty(PROP_ITEM) !== true) {
            darItem(p);
            p.setDynamicProperty(PROP_ITEM, true);
            aviso(p, "Você recebeu o §6Catálogo SONHE§r (bússola). Toque com ela na mão para abrir o menu das 300 estruturas.");
        }
    }, 60);
});

world.afterEvents.itemUse.subscribe((ev) => {
    const it = ev.itemStack;
    if (it && it.typeId === "minecraft:compass" && it.nameTag === NOME_ITEM) {
        system.run(() => menuPrincipal(ev.source));
    }
});

system.afterEvents.scriptEventReceive.subscribe((ev) => {
    const quem = ev.sourceEntity;
    if (!quem || quem.typeId !== "minecraft:player") return;
    if (ev.id === "sonhe:catalogo") system.run(() => menuPrincipal(/** @type {import("@minecraft/server").Player} */ (quem)));
    if (ev.id === "sonhe:item") darItem(/** @type {import("@minecraft/server").Player} */ (quem));
});
