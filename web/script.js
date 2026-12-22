const raiz = document.documentElement;
const paneles = [...document.querySelectorAll('.panel')];
const pestanas = [...document.querySelectorAll('[data-pestana]')];
let contadorDiagramas = 0;
const ESCALA_MINIMA = 0.7;
const diagramas = [...document.querySelectorAll('pre.mermaid')];
diagramas.forEach(diagrama => { diagrama.dataset.fuente = diagrama.textContent; });

function temaActual() {
  return raiz.classList.contains('dark') ? 'dark' : 'default';
}

function colorHex(variable) {
  const lienzo = document.createElement('canvas');
  lienzo.width = lienzo.height = 1;
  const contexto = lienzo.getContext('2d');
  contexto.fillStyle = getComputedStyle(raiz).getPropertyValue(variable).trim();
  contexto.fillRect(0, 0, 1, 1);
  const [rojo, verde, azul] = contexto.getImageData(0, 0, 1, 1).data;
  return '#' + [rojo, verde, azul].map(canal => canal.toString(16).padStart(2, '0')).join('');
}

function configuracionMermaid() {
  const fondo = colorHex('--marca-fondo-pagina-viva');
  const relleno = colorHex('--marca-marca-suave');
  const borde = colorHex('--marca-marca-fuerte');
  const texto = colorHex('--marca-texto-principal');
  return {
    startOnLoad: false,
    theme: 'base',
    themeVariables: {
      fontFamily: getComputedStyle(raiz).getPropertyValue('--marca-tipografia-familia-cuerpo').trim(),
      fontSize: '15px',
      background: fondo,
      primaryColor: relleno,
      primaryTextColor: colorHex('--marca-marca-sobre-suave'),
      primaryBorderColor: borde,
      secondaryColor: colorHex('--marca-senal-suave'),
      secondaryTextColor: colorHex('--marca-senal-sobre-suave'),
      tertiaryColor: colorHex('--marca-fondo-elevado'),
      tertiaryTextColor: texto,
      lineColor: colorHex('--marca-texto-tenue'),
      textColor: texto,
      edgeLabelBackground: fondo,
      noteBkgColor: colorHex('--marca-senal-suave'),
      noteTextColor: colorHex('--marca-senal-sobre-suave'),
      noteBorderColor: colorHex('--marca-senal-medio'),
      actorBkg: relleno,
      actorBorder: borde,
      actorTextColor: colorHex('--marca-marca-sobre-suave'),
      signalColor: colorHex('--marca-texto-secundario'),
      signalTextColor: texto,
      sectionBkgColor: colorHex('--marca-fondo-elevado'),
      altSectionBkgColor: fondo,
      taskBkgColor: borde,
      taskTextColor: colorHex('--marca-marca-sobre-fuerte'),
      taskBorderColor: borde,
      gridColor: colorHex('--marca-borde-suave'),
    },
    flowchart: { nodeSpacing: 48, rankSpacing: 56, padding: 14, curve: 'basis' },
    state: { nodeSpacing: 60, rankSpacing: 70, padding: 14 },
    sequence: { actorMargin: 60, messageMargin: 42, boxMargin: 12, mirrorActors: false },
    themeCSS: '.edgeLabel { padding: 4px 8px; } .edgeLabel p { margin: 0; }',
  };
}

async function dibujarDiagramasVisibles() {
  const pendientes = diagramas.filter(diagrama => !diagrama.closest('.panel').hidden && diagrama.dataset.tema !== temaActual());
  if (!pendientes.length) return;
  try {
    const { default: mermaid } = await import('https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.esm.min.mjs');
    mermaid.initialize(configuracionMermaid());
    for (const diagrama of pendientes) {
      contadorDiagramas += 1;
      const { svg } = await mermaid.render('diagrama-' + contadorDiagramas, diagrama.dataset.fuente);
      diagrama.innerHTML = svg;
      const lienzo = diagrama.querySelector('svg');
      const anchoNatural = lienzo.viewBox.baseVal.width;
      lienzo.style.width = Math.round(anchoNatural) + 'px';
      lienzo.style.maxWidth = '100%';
      lienzo.style.minWidth = Math.round(anchoNatural * ESCALA_MINIMA) + 'px';
      diagrama.dataset.tema = temaActual();
    }
  } catch (error) {
    console.warn('No se pudo dibujar el diagrama', error);
  }
}

function mostrar(id) {
  const destino = paneles.some(panel => panel.id === id) ? id : 'inicio';
  paneles.forEach(panel => { panel.hidden = panel.id !== destino; });
  pestanas.forEach(pestana => pestana.setAttribute('aria-selected', String(pestana.dataset.pestana === destino)));
  raiz.classList.toggle('en-inicio', destino === 'inicio');
  window.scrollTo(0, 0);
  dibujarDiagramasVisibles();
}

pestanas.forEach(pestana => pestana.addEventListener('click', () => {
  history.replaceState(null, '', '#' + pestana.dataset.pestana);
  mostrar(pestana.dataset.pestana);
}));
document.querySelectorAll('[data-ir]').forEach(tarjeta => tarjeta.addEventListener('click', () => {
  history.replaceState(null, '', '#' + tarjeta.dataset.ir);
  mostrar(tarjeta.dataset.ir);
}));
document.querySelector('.firma').addEventListener('click', () => mostrar('inicio'));
document.getElementById('modo').addEventListener('click', () => {
  raiz.classList.toggle('dark');
  dibujarDiagramasVisibles();
});
mostrar(location.hash.slice(1));
window.addEventListener('load', () => window.scrollTo(0, 0));
