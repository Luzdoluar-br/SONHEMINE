// Testes de LÓGICA dos scripts do add-on com a Script API SIMULADA (mock). Não é o Minecraft: prova a lógica (comandos emitidos, coordenadas,
// progresso, retomada), não que o jogo aceita cada chamada. A conferência de tipos contra a API oficial é feita pelo `tsc`.
// Uso: node SONHE_SUBURBIO/TESTES/testes_scripts.mjs
import assert from "node:assert/strict";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { pathToFileURL, fileURLToPath } from "node:url";

const AQUI = path.dirname(fileURLToPath(import.meta.url));
const ADDON = path.join(AQUI, "..", "ADDON");
let falhas = 0, ok = 0;
const teste = async (nome, fn) => {
    try { await fn(); ok++; console.log("  ok  " + nome); } catch (e) { falhas++; console.log("FALHA " + nome + "\n      " + (e && e.message ? e.message : e)); }
};

// ---------------------------------------------------------------------------------------------- mock da API
function criarMundoFalso(raiz) {
    const mods = path.join(raiz, "node_modules", "@minecraft");
    fs.mkdirSync(path.join(mods, "server"), { recursive: true });
    fs.mkdirSync(path.join(mods, "server-ui"), { recursive: true });
    fs.writeFileSync(path.join(mods, "server", "package.json"), '{"name":"@minecraft/server","type":"module","main":"index.js"}');
    fs.writeFileSync(path.join(mods, "server-ui", "package.json"), '{"name":"@minecraft/server-ui","type":"module","main":"index.js"}');
    fs.writeFileSync(path.join(mods, "server", "index.js"), `
const sinal = () => { const f = []; return { subscribe: (cb) => { f.push(cb); return cb; }, emitir: (ev) => f.forEach((cb) => cb(ev)), n: () => f.length }; };
export const estado = { comandos: [], mensagens: [], props: new Map(), jogadores: [], blocos: new Map(), areas: new Set(), falharComando: () => false, carregado: () => true };
export const system = {
    afterEvents: { scriptEventReceive: sinal() },
    run: (fn) => setImmediate(fn),
    runTimeout: (fn, t) => setImmediate(fn),
};
export class ItemStack { constructor(typeId, n) { this.typeId = typeId; this.amount = n; this.nameTag = ""; this.lore = []; } setLore(l) { this.lore = l; } }
function sinalBloco(x, y, z) { const k = x + "," + y + "," + z; if (!estado.blocos.has(k)) estado.blocos.set(k, { texto: "", escritas: 0 }); return estado.blocos.get(k); }
const dimensao = {
    runCommand(c) {
        estado.comandos.push(c);
        if (estado.falharComando(c)) throw new Error("falhou: " + c);
        const m = /^tickingarea add/.test(c); if (m) estado.areas.add(c.split(" ").pop());
        const r = /^tickingarea remove (\\S+)/.exec(c); if (r) estado.areas.delete(r[1]);
        const s = /^setblock (-?\\d+) (-?\\d+) (-?\\d+) minecraft:standing_sign/.exec(c); if (s) sinalBloco(+s[1], +s[2], +s[3]);
        return { successCount: 1 };
    },
    getBlock(p) {
        if (!estado.carregado(p)) return undefined;
        const b = sinalBloco(p.x, p.y, p.z);
        return { getComponent: (id) => id === "minecraft:sign" ? { getText: () => b.texto, setText: (t) => { b.texto = t; b.escritas++; } } : undefined };
    },
};
export const world = {
    afterEvents: { playerSpawn: sinal(), itemUse: sinal() },
    getDimension: () => dimensao,
    getAllPlayers: () => estado.jogadores,
    sendMessage: (t) => estado.mensagens.push(t),
    getDynamicProperty: (k) => estado.props.get(k),
    setDynamicProperty: (k, v) => { estado.props.set(k, v); },
};
export function novoJogador(x, y, z) {
    const props = new Map(), itens = [];
    return {
        typeId: "minecraft:player", location: { x, y, z }, dimension: dimensao, itens, props, teleportes: [], barra: [], msgs: [],
        sendMessage(t) { this.msgs.push(t); },
        getDynamicProperty: (k) => props.get(k), setDynamicProperty: (k, v) => props.set(k, v),
        getComponent: (id) => id === "minecraft:inventory" ? { container: { addItem: (i) => itens.push(i) } } : undefined,
        teleport(p, o) { this.teleportes.push({ p, o }); this.location = { ...p }; },
        onScreenDisplay: { setActionBar(t) { this.__j.barra.push(t); } },
    };
}
`);
    fs.writeFileSync(path.join(mods, "server-ui", "index.js"), `
export const FormCancelationReason = { UserBusy: "UserBusy", UserClosed: "UserClosed" };
class Base { constructor() { this.botoes = []; this.t = ""; this.b = ""; } title(t) { this.t = t; return this; } body(b) { this.b = b; return this; } button(t) { this.botoes.push(t); return this; }
  async show(j) { const r = j.__responder(this); return r; } }
export class ActionFormData extends Base {}
export class MessageFormData extends Base { button1(t) { this.botoes[0] = t; return this; } button2(t) { this.botoes[1] = t; return this; } }
export class ModalFormData extends Base { constructor() { super(); this.campos = []; } textField(a, b) { this.campos.push(a); return this; } }
`);
}

function copiarPack(nome, destino) {
    const src = path.join(ADDON, nome, "scripts");
    fs.mkdirSync(destino, { recursive: true });
    for (const f of fs.readdirSync(src)) fs.copyFileSync(path.join(src, f), path.join(destino, f));
}

const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "sonhe-testes-"));
criarMundoFalso(tmp);
copiarPack("SONHE_SUBURBIO_CATALOGO_BP", path.join(tmp, "cat"));
copiarPack("SONHE_GALERIA_BP", path.join(tmp, "gal"));
const api = await import(pathToFileURL(path.join(tmp, "node_modules", "@minecraft", "server", "index.js")).href);
const { estado, novoJogador, world, system } = api;
const reset = () => { estado.comandos.length = 0; estado.mensagens.length = 0; estado.props.clear(); estado.blocos.clear(); estado.areas.clear(); estado.jogadores.length = 0; estado.falharComando = () => false; estado.carregado = () => true; };
const lig = (j) => { j.onScreenDisplay.__j = j; return j; };
const roteiro = (j, passos) => { const fila = [...passos]; j.__responder = (form) => { const p = fila.shift(); if (!p) return { canceled: true }; return p(form); }; };
const botao = (txt) => (form) => { const i = form.botoes.findIndex((b) => String(b).includes(txt)); if (i < 0) throw new Error(`botão "${txt}" não existe em [${form.botoes.slice(0, 8).join(" | ")}...]`); return { canceled: false, selection: i }; };
const ate = async (cond, ms = 20000) => { const t0 = Date.now(); while (!cond()) { if (Date.now() - t0 > ms) throw new Error("tempo esgotado"); await new Promise((r) => setTimeout(r, 5)); } };

// ---------------------------------------------------------------------------------------------- catálogo
await import(pathToFileURL(path.join(tmp, "cat", "main.js")).href);
const dadosCat = await import(pathToFileURL(path.join(tmp, "cat", "dados.js")).href);
console.log("Catálogo: %d estruturas, %d categorias", dadosCat.ESTRUTURAS_RAW.length, dadosCat.CATEGORIAS.length);

await teste("catálogo: dados consistentes (IDs únicos, tamanhos positivos, categorias somam o total)", () => {
    const ids = dadosCat.ESTRUTURAS_RAW.map((r) => r[0]);
    assert.equal(new Set(ids).size, ids.length);
    assert.ok(dadosCat.ESTRUTURAS_RAW.every((r) => r[3] > 0 && r[4] > 0 && r[5] > 0 && r[3] <= 48 && r[5] <= 48 && r[4] <= 40));
    assert.equal(dadosCat.CATEGORIAS.reduce((a, c) => a + c.n, 0), ids.length);
});

await teste("catálogo: jogador novo recebe a bússola nomeada uma única vez", async () => {
    reset();
    const j = lig(novoJogador(100.5, 70, 100.5)); estado.jogadores.push(j);
    world.afterEvents.playerSpawn.emitir({ player: j, initialSpawn: true });
    await ate(() => j.itens.length === 1);
    assert.equal(j.itens[0].typeId, "minecraft:compass");
    assert.ok(j.itens[0].nameTag.includes("Catálogo SONHE"));
    world.afterEvents.playerSpawn.emitir({ player: j, initialSpawn: true });
    await new Promise((r) => setTimeout(r, 50));
    assert.equal(j.itens.length, 1);
});

const primeiro = dadosCat.ESTRUTURAS_RAW[0];
await teste("catálogo: colocar à frente emite structure load com coordenadas certas (frente = norte, 0_degrees)", async () => {
    reset();
    const j = lig(novoJogador(100.5, 70, 100.5));
    const [id, , , w, h, d] = primeiro;
    roteiro(j, [botao(dadosCat.CATEGORIAS[0].nome), botao(id), botao("Colocar à minha frente"), () => ({ canceled: true })]);
    system.afterEvents.scriptEventReceive.emitir({ id: "sonhe:catalogo", sourceEntity: j, message: "" });
    await ate(() => estado.comandos.some((c) => c.startsWith("structure load sonhe:")));
    const x = Math.floor(100.5 - w / 2), y = 70 - 1, z = 100 + 3;
    assert.ok(estado.comandos.includes(`structure load sonhe:${id.toLowerCase()} ${x} ${y} ${z} 0_degrees`), estado.comandos.join(" ; "));
    assert.ok(estado.comandos.includes(`structure save sonhe_desfazer ${x} ${y} ${z} ${x + w - 1} ${y + h - 1} ${z + d - 1} memory`));
    assert.ok(estado.comandos.every((c) => !c.includes("90_degrees") && !c.includes("180_degrees") && !c.includes("270_degrees")), "nenhuma rotação além de 0");
});

await teste("catálogo: colocar aqui usa o canto noroeste nos pés; remover placa apaga o bloco da placa", async () => {
    reset();
    const j = lig(novoJogador(10.2, 65, -20.7));
    const [id, , , w, h, d, sx] = primeiro;
    roteiro(j, [botao("Remover a placa"), botao(dadosCat.CATEGORIAS[0].nome), botao(id), botao("Colocar aqui"), () => ({ canceled: true })]);
    system.afterEvents.scriptEventReceive.emitir({ id: "sonhe:catalogo", sourceEntity: j, message: "" });
    await ate(() => estado.comandos.some((c) => c.startsWith("setblock")));
    assert.ok(estado.comandos.includes(`structure load sonhe:${id.toLowerCase()} 10 64 -21 0_degrees`), estado.comandos.join(" ; "));
    assert.ok(estado.comandos.includes(`setblock ${10 + sx} 65 -21 air`));
});

await teste("catálogo: desfazer recarrega a área salva", async () => {
    reset();
    const j = lig(novoJogador(50.5, 70, 50.5));
    const [id, , , w] = primeiro;
    roteiro(j, [botao(dadosCat.CATEGORIAS[0].nome), botao(id), botao("Colocar à minha frente"), () => ({ canceled: true }), () => ({ canceled: true })]);
    system.afterEvents.scriptEventReceive.emitir({ id: "sonhe:catalogo", sourceEntity: j, message: "" });
    await ate(() => j.props.size > 0 && estado.comandos.some((c) => c.startsWith("structure load sonhe:")));
    await new Promise((r) => setTimeout(r, 30));
    roteiro(j, [botao("Desfazer")]);
    system.afterEvents.scriptEventReceive.emitir({ id: "sonhe:catalogo", sourceEntity: j, message: "" });
    await ate(() => estado.comandos.some((c) => c.startsWith("structure load sonhe_desfazer")));
});

await teste("catálogo: falha do comando avisa o jogador sem quebrar", async () => {
    reset();
    estado.falharComando = (c) => c.startsWith("structure load sonhe:");
    const j = lig(novoJogador(1.5, 70, 1.5));
    roteiro(j, [botao(dadosCat.CATEGORIAS[0].nome), botao(primeiro[0]), botao("Colocar aqui"), () => ({ canceled: true })]);
    system.afterEvents.scriptEventReceive.emitir({ id: "sonhe:catalogo", sourceEntity: j, message: "" });
    await ate(() => j.msgs.some((m) => m.includes("Não consegui colocar")));
});

await teste("catálogo: busca por ID e por nome sem acento", async () => {
    reset();
    const j = lig(novoJogador(0.5, 70, 0.5));
    const alvo = dadosCat.ESTRUTURAS_RAW[Math.floor(dadosCat.ESTRUTURAS_RAW.length / 2)];
    roteiro(j, [botao("Procurar"), () => ({ canceled: false, formValues: [alvo[0].toLowerCase()] }), botao("Colocar aqui"), () => ({ canceled: true })]);
    system.afterEvents.scriptEventReceive.emitir({ id: "sonhe:catalogo", sourceEntity: j, message: "" });
    await ate(() => estado.comandos.some((c) => c.startsWith(`structure load sonhe:${alvo[0].toLowerCase()} `)));
});

// ---------------------------------------------------------------------------------------------- galeria
await import(pathToFileURL(path.join(tmp, "gal", "main.js")).href);
const dg = await import(pathToFileURL(path.join(tmp, "gal", "dados.js")).href);
console.log("Galeria: %d lotes", dg.N_LOTES);

await teste("galeria: dados coerentes (N_LOTES, unidades sem sobreposição, estrutura dentro do lote)", () => {
    assert.equal(dg.LOTES_RAW.length, dg.N_LOTES);
    const caixas = dg.LOTES_RAW.map((r) => [r[3], r[4], r[3] + dg.UNIDADE - 1, r[4] + dg.UNIDADE - 1]);
    for (let i = 0; i < caixas.length; i++) for (let j = i + 1; j < caixas.length; j++) {
        const a = caixas[i], b = caixas[j];
        assert.ok(a[2] < b[0] || b[2] < a[0] || a[3] < b[1] || b[3] < a[1], `lotes ${i} e ${j} se sobrepõem`);
    }
    for (const r of dg.LOTES_RAW) {
        const [, , , ux, uz, px, pz, , , w, , d] = r;
        assert.ok(px >= ux + 4 && px + w <= ux + dg.UNIDADE - 4 && pz >= uz + 4 && pz + d <= uz + dg.UNIDADE - 4, r[0] + " fora do lote");
    }
});

await teste("galeria: constrói todos os lotes na ordem, com área de carregamento pareada, structure load certo e textos de placa", async () => {
    reset();
    const j = lig(novoJogador(28.5, dg.GY + 1, -5.5)); estado.jogadores.push(j);
    world.afterEvents.playerSpawn.emitir({ player: j, initialSpawn: true });
    await ate(() => world.getDynamicProperty("sonhe_gal_prog") === dg.N_LOTES, 120000);
    const cmds = estado.comandos;
    const loads = cmds.filter((c) => c.startsWith("structure load sonhe:"));
    assert.equal(loads.length, dg.N_LOTES);
    dg.LOTES_RAW.forEach((r, i) => assert.equal(loads[i], `structure load sonhe:${r[0].toLowerCase()} ${r[5]} ${dg.GY} ${r[6]} 0_degrees`));
    const adds = cmds.filter((c) => c.startsWith("tickingarea add")).length, rems = cmds.filter((c) => c.startsWith("tickingarea remove")).length;
    assert.ok(rems >= adds, "toda área criada é removida");
    assert.equal(estado.areas.size, 0, "nenhuma área de carregamento sobra");
    assert.equal(cmds.filter((c) => /^setblock .* minecraft:standing_sign \["ground_sign_direction"=8\]$/.test(c)).length, dg.N_LOTES, "um marcador por lote, virado ao norte");
    const r0 = dg.LOTES_RAW[0];
    assert.equal(estado.blocos.get(`${r0[7]},${dg.GY + 1},${r0[4] + 3}`).texto, r0[12].split("|").join("\n"), "texto do marcador");
    assert.equal(estado.blocos.get(`${r0[5] + r0[8]},${dg.GY + 1},${r0[6]}`).texto, r0[12].split("|").join("\n"), "placa da estrutura conferida/corrigida");
    assert.ok(cmds.includes("gamerule dodaylightcycle false") && cmds.includes("time set 6000"));
});

await teste("galeria: retoma de onde parou e não reconstrói o que já está pronto", async () => {
    reset();
    const resto = Math.min(3, dg.N_LOTES);
    estado.props.set("sonhe_gal_prog", dg.N_LOTES - resto);
    const j = lig(novoJogador(0.5, dg.GY + 1, 0.5)); estado.jogadores.push(j);
    world.afterEvents.playerSpawn.emitir({ player: j, initialSpawn: true });
    await ate(() => world.getDynamicProperty("sonhe_gal_prog") === dg.N_LOTES);
    assert.equal(estado.comandos.filter((c) => c.startsWith("structure load sonhe:")).length, resto);
    assert.ok(dg.N_LOTES - resto === 0 || !estado.comandos.includes("gamerule dodaylightcycle false"), "só configura o mundo no início");
});

await teste("galeria: se a área nunca carrega, desiste do lote, limpa a área e segue (sem travar)", async () => {
    reset();
    estado.carregado = () => false;
    estado.props.set("sonhe_gal_prog", dg.N_LOTES - 1);
    const j = lig(novoJogador(0.5, dg.GY + 1, 0.5)); estado.jogadores.push(j);
    world.afterEvents.playerSpawn.emitir({ player: j, initialSpawn: true });
    await ate(() => world.getDynamicProperty("sonhe_gal_prog") === dg.N_LOTES, 60000);
    assert.equal(estado.areas.size, 0);
    assert.ok(estado.mensagens.some((m) => m.includes("problema")), "avisa o problema");
});

await teste("galeria: guia teleporta para o lote certo, de frente para o sul (lendo a placa), e vai ao próximo/anterior", async () => {
    reset();
    const j = lig(novoJogador(0.5, dg.GY + 1, 0.5));
    const alvo = dg.LOTES_RAW[Math.min(5, dg.N_LOTES - 1)];
    system.afterEvents.scriptEventReceive.emitir({ id: "sonhe_gal:ir", sourceEntity: j, message: alvo[0].toLowerCase() });
    await ate(() => j.teleportes.length === 1);
    assert.deepEqual(j.teleportes[0].p, { x: alvo[7] + 0.5, y: dg.GY + 1, z: alvo[4] + 1.5 });
    assert.equal(j.teleportes[0].o.rotation.y, 0);
    roteiro(j, [botao("Lote seguinte")]);
    system.afterEvents.scriptEventReceive.emitir({ id: "sonhe_gal:menu", sourceEntity: j, message: "" });
    await ate(() => j.teleportes.length === 2);
    const prox = dg.LOTES_RAW[Math.min(6, dg.N_LOTES - 1)];
    assert.equal(j.teleportes[1].p.x, prox[7] + 0.5);
});

console.log(`\n${ok} testes passaram, ${falhas} falharam`);
fs.rmSync(tmp, { recursive: true, force: true });
process.exit(falhas ? 1 : 0);
