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
  45: {
    titulo: "Meio do caminho até o zênite",
    distancia: [749, 37411],
    atraso: [2.5, 124.79],
    fim: [5.0, 249.58],
    rtt: [10.0, 499.15],
    perdaDesc: [171.52, 205.49],
    snr: [35.04, 1.07],
    capacidade: [419.0, 42.8],
    contexto:
      "A 45° o satélite está a meio caminho do zênite. Subir no céu ajuda muito o LEO e pouco o GEO.",
    leo: "O caminho encurta para 749 km e o atraso de ida e volta cai para 10 ms. O SNR sobe para 35 dB e a capacidade teórica passa de 390 para 419 Mbit/s.",
    geo: "A distância quase não muda, de 38.609 para 37.411 km, e o SNR continua em torno de 1 dB.",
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
      "A 60° está o melhor enlace dos três. De 30° para cá, o LEO ganha 4 dB de SNR; o GEO ganha menos de 0,5 dB.",
    leo: "Fica a 627 km, com ida e volta de 8,4 ms, SNR de 36,6 dB e capacidade de 438 Mbit/s.",
    geo: "Ainda exige 487 ms de ida e volta, e o SNR só chega a 1,3 dB.",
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

const estado = { tela: "modo", elev: 30 };

const tela = document.querySelector("#tela");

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
  const celulas = [30, 45, 60]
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
    <p class="intro">Os três modos usam o mesmo enlace. O que muda é a elevação das estações. No LEO, subir de 30° para 60° encurta bastante o caminho. No GEO, o satélite já está tão longe que o mesmo giro quase não altera o enlace.</p>
    <div class="modos">
      ${[30, 45, 60].map((e) => `<div class="ceu-btn ceu-estatico">${ceu(e)}<span class="ceu-txt"><strong>${e}°</strong><span>LEO a ${fmt(MODOS[e].distancia[0], 0)} km</span></span></div>`).join("")}
    </div>
    <h2 class="secao"><span class="cor-leo">LEO</span> em cima, <span class="cor-geo">GEO</span> embaixo</h2>
    <div class="tabela-wrap">
      <table>
        <thead>
          <tr><th>Grandeza</th><th>30°</th><th>45°</th><th>60°</th><th>De 30° para 60°</th></tr>
        </thead>
        <tbody>
          ${linha("Distância", "distancia", 0, "km", "LEO −37%; GEO −5%")}
          ${linha("Ida e volta", "rtt", 2, "ms", "LEO −4,9 ms; GEO −28 ms")}
          ${linha("Atraso de uma estação à outra", "fim", 2, "ms", "LEO 6,62 → 4,18 ms")}
          ${linha("Perda na descida", "perdaDesc", 2, "dB", "LEO −4,0 dB; GEO −0,5 dB")}
          ${linha("SNR total", "snr", 2, "dB", "LEO +4,0 dB; GEO +0,5 dB")}
          ${linha("Capacidade", "capacidade", 1, "Mbit/s", "LEO +48 Mbit/s; GEO +3 Mbit/s")}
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
        <p>De 30° para 60° a distância cai de 993 para 627 km. O sinal chega 4 dB mais forte e a ida e volta passa de 13,3 para 8,4 ms. Para quem está na estação, apontar mais alto melhora o enlace de forma visível.</p>
      </article>
      <article class="destaque">
        <h3>O GEO quase não muda</h3>
        <p>A distância só cai de 38.609 para 36.519 km. O SNR sai de 0,80 para 1,28 dB e a ida e volta continua perto de meio segundo. Um satélite geoestacionário fica tão longe que 30° ou 60° é quase o mesmo enlace.</p>
      </article>
      <article class="destaque largo">
        <h3>O que não depende da elevação escolhida</h3>
        <p>O desvio Doppler de ±275 kHz e a passagem de 7,9 min descrevem o LEO cruzando o céu inteiro, do horizonte até o zênite, e não um único ângulo. O GEO não tem Doppler e permanece visível o tempo todo. Por isso essas duas linhas são iguais nos três modos. Nas figuras de distância, atraso, potência, SNR e capacidade, a curva também é a mesma: só anda a marca da elevação lida.</p>
      </article>
    </div>
    <p class="rodape">Em qualquer um dos três ângulos a conclusão do experimento se mantém: o LEO vence em atraso, perda e capacidade; o GEO vence em estabilidade e cobertura contínua.</p>`;
}

function desenhar() {
  const atual = {
    "#item-30": estado.tela === "modo" && estado.elev === 30,
    "#item-45": estado.tela === "modo" && estado.elev === 45,
    "#item-60": estado.tela === "modo" && estado.elev === 60,
    "#aba-comparar": estado.tela === "comparar",
  };
  for (const [id, ativo] of Object.entries(atual)) {
    const item = document.querySelector(id);
    if (ativo) item.setAttribute("aria-current", "page");
    else item.removeAttribute("aria-current");
  }
  if (estado.tela === "comparar") desenharComparar();
  else desenharModo();
  history.replaceState(null, "", estado.tela === "comparar" ? "#comparar" : `#${estado.elev}`);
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

document.addEventListener("keydown", (evento) => {
  if (evento.key === "Escape") fechar();
});

const hash = location.hash.replace("#", "");
if (hash === "comparar") estado.tela = "comparar";
else if (MODOS[hash]) estado.elev = Number(hash);

desenhar();
