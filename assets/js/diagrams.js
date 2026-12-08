import mermaid from 'https://cdn.jsdelivr.net/npm/mermaid@11.12.2/dist/mermaid.esm.min.mjs';

const blocks = [...document.querySelectorAll('.mermaid')];
const sources = blocks.map(block => block.textContent);
let queue = Promise.resolve();
function render() {
  queue = queue.then(async () => {
    mermaid.initialize({
      startOnLoad: false,
      securityLevel: 'strict',
      theme: document.documentElement.dataset.theme === 'dark' ? 'dark' : 'neutral'
    });
    blocks.forEach((block, i) => {
      block.removeAttribute('data-processed');
      block.textContent = sources[i];
    });
    await mermaid.run({nodes: blocks});
  }).catch(error => console.error('Diagram rendering failed:', error));
}
render();
new MutationObserver(render).observe(document.documentElement, {attributes: true, attributeFilter: ['data-theme']});
