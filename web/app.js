const MODOS = {
  30: {
    titulo: "Referência do experimento",
    distancia: [993, 38609],
    atraso: [3.31, 128.79],
    fim: [6.62, 257.57],
    rtt: [13.25, 515.14],
    perdaDesc: [173.97, 205.77],
    snr: [32.59, 0.8],
    capacidade: [389.8, 41.0],
    contexto:
      "A 30° o satélite já está bem acima do horizonte, mas ainda longe do zênite. É a elevação usada como referência no projeto.",
    leo: "Está a 993 km: uma mensagem vai e volta em 13 ms. Com os mesmos equipamentos, o SNR total fica em 32,6 dB.",
    geo: "A 38.609 km, leva 515 ms no mesmo percurso, cerca de 39 vezes mais. O SNR total é de apenas 0,8 dB.",
  },
  60: {
    titulo: "Satélite alto no céu",
    distancia: [627, 36519],
    atraso: [2.09, 121.81],
    fim: [4.18, 243.63],
    rtt: [8.36, 487.26],
    perdaDesc: [169.98, 205.28],
    snr: [36.59, 1.28],
    capacidade: [437.5, 44.2],
    contexto:
      "A 60° o satélite está alto, entre a referência de 30° e o zênite. O LEO já ganhou 4 dB de SNR; o GEO ganhou menos de 0,5 dB.",
    leo: "Fica a 627 km, com ida e volta de 8,4 ms, SNR de 36,6 dB e capacidade de 438 Mbit/s.",
    geo: "Ainda exige 487 ms de ida e volta, e o SNR só chega a 1,3 dB.",
  },
  90: {
    titulo: "Satélite no zênite",
    distancia: [550, 35786],
    atraso: [1.83, 119.37],
    fim: [3.67, 238.74],
    rtt: [7.34, 477.48],
    perdaDesc: [168.84, 205.11],
    snr: [37.72, 1.46],
    capacidade: [451.1, 45.4],
    contexto:
      "A 90° o satélite está a pino. É o caminho mais curto dos três e o melhor enlace.",
    leo: "A distância é a própria altitude, 550 km. A ida e volta cai para 7,3 ms, o SNR chega a 37,7 dB e a capacidade teórica a 451 Mbit/s.",
    geo: "Mesmo no zênite continua a 35.786 km, com 477 ms de ida e volta e SNR de 1,5 dB.",
  },
};

const FIXO = { dopplerDesc: 275.4, dopplerSub: 321.3, passagem: 7.9 };

const FIGURAS = [
  ["distancia_vs_elevacao.png", "Distância × elevação", "A curva é a mesma nos três modos. A marca pontilhada lê a distância nesta elevação."],
  ["atraso_vs_elevacao.png", "Atraso por trecho", "O atraso é a distância dividida pela velocidade da luz. A marca mostra o valor deste modo."],
  ["perda_frequencia.png", "Perda × frequência", "Aqui a curva muda de verdade: a distância desta elevação entra na perda. Dobrar a frequência soma 6 dB."],
  ["potencia_vs_elevacao.png", "Potência recebida", "Quanto maior a elevação, menor a perda e mais forte o sinal que chega."],
  ["snr_vs_elevacao.png", "Relação sinal/ruído", "O SNR total fica abaixo da descida, porque o ruído dos dois trechos se soma."],
  ["capacidade_vs_elevacao.png", "Capacidade de Shannon", "Limite teórico do enlace, não a velocidade de um serviço real."],
  ["doppler_vs_tempo.png", "Doppler na passagem LEO", "O pico não muda. As linhas verticais só marcam o instante em que a elevação vale o ângulo deste modo."],
];


const estado = { tela: "modo", elev: 30, controle: 30 };

const RAIO_TERRA = 6_371_000;
const LUZ = 299_792_458;
const BOLTZMANN = 1.380649e-23;
const ALTURA = { LEO: 550_000, GEO: 35_786_000 };
const SUBIDA_P = { f: 14e9, p: 50, gt: 45, gr: 30, t: 500, b: 36e6, lo: 2 };
const DESCIDA_P = { f: 12e9, p: 20, gt: 30, gr: 35, t: 150, b: 36e6, lo: 2 };

const tela = document.querySelector("#tela");

function distanciaMetros(h, elev) {
  const angulo = (elev * Math.PI) / 180;
  const raio = RAIO_TERRA + h;
  return Math.sqrt(raio ** 2 - (RAIO_TERRA * Math.cos(angulo)) ** 2) - RAIO_TERRA * Math.sin(angulo);
}

function snrDoTrecho(d, trecho) {
  const perda = 20 * Math.log10((4 * Math.PI * d * trecho.f) / LUZ);
  const recebida = 10 * Math.log10(trecho.p) + trecho.gt + trecho.gr - perda - trecho.lo;
  const ruido = 10 * Math.log10(BOLTZMANN * trecho.t * trecho.b);
  return { perda, snr: recebida - ruido };
}

function enlaceNaElevacao(h, elev) {
  const d = distanciaMetros(h, elev);
  const subida = snrDoTrecho(d, SUBIDA_P);
  const descida = snrDoTrecho(d, DESCIDA_P);
  const subidaLinear = 10 ** (subida.snr / 10);
  const descidaLinear = 10 ** (descida.snr / 10);
  return {
    distancia: d / 1000,
    rtt: (4 * d / LUZ) * 1000,
    perda: descida.perda,
    snr: 10 * Math.log10(1 / (1 / subidaLinear + 1 / descidaLinear)),
  };
}

function areaControle() {
  return `<section class="controle" aria-label="Controle de elevação">
    <div class="controle-topo">
      <div>
        <p class="sobretitulo">Explorar</p>
        <h2>Controle de elevação</h2>
        <p>O mesmo ângulo vale para as duas estações. Distância, atraso, perda e SNR são recalculados na hora.</p>
      </div>
      <p class="controle-valor"><strong id="controle-graus">${estado.controle}</strong><span>°</span></p>
    </div>
    <label class="trilho">
      <span>10°</span>
      <input id="elev-controle" type="range" min="10" max="90" step="1" value="${estado.controle}" aria-label="Elevação em graus">
      <span>90°</span>
    </label>
    <div class="metricas" id="controle-numeros"></div>
  </section>`;
}

function preencherControle() {
  const caixa = document.querySelector("#controle-numeros");
  if (!caixa) return;
  const leo = enlaceNaElevacao(ALTURA.LEO, estado.controle);
  const geo = enlaceNaElevacao(ALTURA.GEO, estado.controle);
  document.querySelector("#controle-graus").textContent = String(estado.controle);
  caixa.innerHTML = [
    par("Distância", [leo.distancia, geo.distancia], 0, "km"),
    par("Ida e volta", [leo.rtt, geo.rtt], 2, "ms"),
    par("Perda na descida", [leo.perda, geo.perda], 2, "dB"),
    par("SNR total", [leo.snr, geo.snr], 2, "dB"),
  ].join("");
}

function fmt(valor, casas) {
  return valor.toLocaleString("pt-BR", {
    minimumFractionDigits: casas,
    maximumFractionDigits: casas,
  });
}

function ceu(elev) {
  const rad = (elev * Math.PI) / 180;
  const x = 18 + Math.cos(rad) * 78;
  const y = 78 - Math.sin(rad) * 70;
  const arco = `M ${18 + 26} 78 A 26 26 0 0 0 ${18 + Math.cos(rad) * 26} ${78 - Math.sin(rad) * 26}`;
  return `<svg viewBox="0 0 120 92" width="84" height="64" aria-hidden="true">
    <line x1="8" y1="78" x2="112" y2="78" stroke="#c8bfb2" stroke-width="1.5"/>
    <line x1="18" y1="78" x2="${x.toFixed(1)}" y2="${y.toFixed(1)}" stroke="#0068a0" stroke-width="1.6"/>
    <path d="${arco}" fill="none" stroke="#a04419" stroke-width="1.4"/>
    <circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="3.2" fill="#0068a0"/>
    <circle cx="18" cy="78" r="2.4" fill="#1c1915"/>
  </svg>`;
}

function par(rotulo, valores, casas, unidade) {
  return `<div class="metrica">
    <p>${rotulo}</p>
    <div class="par">
      <div class="leo"><small>LEO</small><b>${fmt(valores[0], casas)} <span>${unidade}</span></b></div>
      <div class="geo"><small>GEO</small><b>${fmt(valores[1], casas)} <span>${unidade}</span></b></div>
    </div>
  </div>`;
}

function desenharModo() {
  const m = MODOS[estado.elev];
  const figuras = FIGURAS.map(([arquivo, titulo, texto]) => `
    <button type="button" class="figura" data-acao="ampliar"
      data-src="../figuras/${estado.elev}graus/${arquivo}" data-legenda="${titulo}. ${texto}">
      <img src="../figuras/${estado.elev}graus/${arquivo}" alt="${titulo} a ${estado.elev} graus">
      <span class="zoom">Ampliar</span>
      <span class="legenda"><strong>${titulo}</strong>${texto}</span>
    </button>`).join("");

  tela.innerHTML = `
    <p class="intro">Elevação de ${estado.elev}°: o ângulo do satélite acima do horizonte. Quanto mais alto, mais curto o caminho até a estação. Troque o modo pelo menu.</p>
    <section class="metricas">
      ${par("Distância", m.distancia, 0, "km")}
      ${par("Ida e volta", m.rtt, 2, "ms")}
      ${par("Perda na descida", m.perdaDesc, 2, "dB")}
      ${par("SNR total", m.snr, 2, "dB")}
    </section>
    <section class="leitura">
      <h2>${estado.elev}° · ${m.titulo}</h2>
      <p>${m.contexto}</p>
      <div class="leitura-grade">
        <p><strong class="cor-leo">LEO.</strong> ${m.leo}</p>
        <p><strong class="cor-geo">GEO.</strong> ${m.geo}</p>
      </div>
      <p class="leitura-nota">A capacidade teórica fica em ${fmt(m.capacidade[0], 1)} Mbit/s no LEO e ${fmt(m.capacidade[1], 1)} Mbit/s no GEO. O Doppler máximo na descida continua ±${fmt(FIXO.dopplerDesc, 1)} kHz, e a passagem do LEO dura ${fmt(FIXO.passagem, 1)} min.</p>
    </section>
    <div class="galeria">${figuras}</div>
    <p class="rodape">Figuras em figuras/${estado.elev}graus/. Os mesmos equipamentos são usados nas duas órbitas, então a diferença entre LEO e GEO vem da distância.</p>`;
}

function celula(leo, geo) {
  const baixo = geo === undefined ? "" : `<br><span class="cor-geo">${geo}</span>`;
  return `<td><span class="cor-leo">${leo}</span>${baixo}</td>`;
}

function linha(nome, chave, casas, unidade, variacao) {
  const celulas = [30, 60, 90]
    .map((e) => celula(fmt(MODOS[e][chave][0], casas), fmt(MODOS[e][chave][1], casas)))
    .join("");
  return `<tr>
    <td>${nome} <small>(${unidade})</small></td>
    ${celulas}
    <td class="muda">${variacao}</td>
  </tr>`;
}

function desenharComparar() {
  tela.innerHTML = `
    <p class="intro">Os três modos usam o mesmo enlace. O que muda é a elevação das estações. No LEO, subir de 30° para 90° encurta bastante o caminho. No GEO, o satélite já está tão longe que o mesmo giro quase não altera o enlace.</p>
    <div class="modos">
      ${[30, 60, 90].map((e) => `<div class="ceu-btn ceu-estatico">${ceu(e)}<span class="ceu-txt"><strong>${e}°</strong><span>LEO a ${fmt(MODOS[e].distancia[0], 0)} km</span></span></div>`).join("")}
    </div>
    <h2 class="secao"><span class="cor-leo">LEO</span> em cima, <span class="cor-geo">GEO</span> embaixo</h2>
    <div class="tabela-wrap">
      <table>
        <thead>
          <tr><th>Grandeza</th><th>30°</th><th>60°</th><th>90°</th><th>De 30° para 90°</th></tr>
        </thead>
        <tbody>
          ${linha("Distância", "distancia", 0, "km", "LEO −45%; GEO −7%")}
          ${linha("Ida e volta", "rtt", 2, "ms", "LEO −5,9 ms; GEO −38 ms")}
          ${linha("Atraso de uma estação à outra", "fim", 2, "ms", "LEO 6,62 → 3,67 ms")}
          ${linha("Perda na descida", "perdaDesc", 2, "dB", "LEO −5,1 dB; GEO −0,7 dB")}
          ${linha("SNR total", "snr", 2, "dB", "LEO +5,1 dB; GEO +0,7 dB")}
          ${linha("Capacidade", "capacidade", 1, "Mbit/s", "LEO +61 Mbit/s; GEO +4 Mbit/s")}
          <tr>
            <td>Doppler na descida <small>(kHz)</small></td>
            ${celula("±" + fmt(FIXO.dopplerDesc, 1), "0")}
            ${celula("±" + fmt(FIXO.dopplerDesc, 1), "0")}
            ${celula("±" + fmt(FIXO.dopplerDesc, 1), "0")}
            <td class="parado">não muda</td>
          </tr>
          <tr>
            <td>Passagem do LEO <small>(min)</small></td>
            ${celula(fmt(FIXO.passagem, 1))}
            ${celula(fmt(FIXO.passagem, 1))}
            ${celula(fmt(FIXO.passagem, 1))}
            <td class="parado">não muda</td>
          </tr>
        </tbody>
      </table>
    </div>
    <div class="destaques">
      <article class="destaque">
        <h3>O LEO sente a elevação</h3>
        <p>De 30° para 90° a distância cai de 993 para 550 km. O sinal chega 5,1 dB mais forte e a ida e volta passa de 13,3 para 7,3 ms. Para quem está na estação, apontar mais alto melhora o enlace de forma visível.</p>
      </article>
      <article class="destaque">
        <h3>O GEO quase não muda</h3>
        <p>A distância só cai de 38.609 para 35.786 km. O SNR sai de 0,80 para 1,46 dB e a ida e volta continua perto de meio segundo. Um satélite geoestacionário fica tão longe que 30° ou 90° é quase o mesmo enlace.</p>
      </article>
      <article class="destaque largo">
        <h3>O que não depende da elevação escolhida</h3>
        <p>O desvio Doppler de ±275 kHz e a passagem de 7,9 min descrevem o LEO cruzando o céu inteiro, do horizonte até o zênite, e não um único ângulo. O GEO não tem Doppler e permanece visível o tempo todo. Por isso essas duas linhas são iguais nos três modos. Nas figuras de distância, atraso, potência, SNR e capacidade, a curva também é a mesma: só anda a marca da elevação lida.</p>
      </article>
    </div>
    <p class="rodape">Em qualquer um dos três ângulos a conclusão do experimento se mantém: o LEO vence em atraso, perda e capacidade; o GEO vence em estabilidade e cobertura contínua.</p>`;
}

function desenharControle() {
  tela.innerHTML = `
    <p class="intro">Escolha qualquer elevação entre 10° e 90°. Os números usam as mesmas fórmulas da simulação. As figuras de 30°, 60° e 90° continuam naqueles modos.</p>
    ${areaControle()}`;
}

function desenhar() {
  const atual = {
    "#item-30": estado.tela === "modo" && estado.elev === 30,
    "#item-60": estado.tela === "modo" && estado.elev === 60,
    "#item-90": estado.tela === "modo" && estado.elev === 90,
    "#aba-comparar": estado.tela === "comparar",
    "#aba-controle": estado.tela === "controle",
  };
  for (const [id, ativo] of Object.entries(atual)) {
    const item = document.querySelector(id);
    if (ativo) item.setAttribute("aria-current", "page");
    else item.removeAttribute("aria-current");
  }
  if (estado.tela === "comparar") desenharComparar();
  else if (estado.tela === "controle") desenharControle();
  else desenharModo();
  preencherControle();
  const hashTela = { comparar: "#comparar", controle: "#controle" };
  history.replaceState(null, "", hashTela[estado.tela] || `#${estado.elev}`);
}

function abrir(src, legenda) {
  const luz = document.querySelector("#luz");
  document.querySelector("#luz-img").src = src;
  document.querySelector("#luz-img").alt = legenda;
  document.querySelector("#luz-legenda").textContent = legenda;
  luz.hidden = false;
}

function fechar() {
  document.querySelector("#luz").hidden = true;
}

document.body.addEventListener("click", (evento) => {
  const alvo = evento.target.closest("[data-acao]");
  if (!alvo) {
    if (evento.target.id === "luz") fechar();
    return;
  }
  if (alvo.dataset.acao === "tela") {
    estado.tela = alvo.dataset.tela;
    desenhar();
  } else if (alvo.dataset.acao === "elev") {
    estado.elev = Number(alvo.dataset.elev);
    estado.tela = "modo";
    desenhar();
  } else if (alvo.dataset.acao === "ampliar") {
    abrir(alvo.dataset.src, alvo.dataset.legenda);
  } else if (alvo.dataset.acao === "fechar") {
    fechar();
  }
});

document.body.addEventListener("input", (evento) => {
  if (evento.target.id !== "elev-controle") return;
  estado.controle = Number(evento.target.value);
  preencherControle();
});

document.addEventListener("keydown", (evento) => {
  if (evento.key === "Escape") fechar();
});

const hash = location.hash.replace("#", "");
if (hash === "comparar" || hash === "controle") estado.tela = hash;
else if (MODOS[hash]) estado.elev = Number(hash);

desenhar();
