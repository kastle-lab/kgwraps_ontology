const prefixes = `PREFIX owl: <http://www.w3.org/2002/07/owl#>
PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>`;
const examples = [
  ['Classes and labels', `${prefixes}
SELECT DISTINCT ?class ?label WHERE {
  ?class rdf:type owl:Class .
  FILTER(isIRI(?class))
  OPTIONAL { ?class rdfs:label ?label }
} ORDER BY ?class LIMIT 100`],
  ['Object properties', `${prefixes}
SELECT DISTINCT ?property ?label WHERE {
  ?property rdf:type owl:ObjectProperty .
  FILTER(isIRI(?property))
  OPTIONAL { ?property rdfs:label ?label }
} ORDER BY ?property LIMIT 100`],
  ['Class hierarchy', `${prefixes}
SELECT ?class ?parent WHERE {
  ?class rdfs:subClassOf ?parent .
  FILTER(isIRI(?class) && isIRI(?parent))
} ORDER BY ?class LIMIT 100`],
  ['Find terms by label', `${prefixes}
SELECT ?term ?label WHERE {
  ?term rdfs:label ?label .
  FILTER(CONTAINS(LCASE(STR(?label)), "material"))
} LIMIT 100`],
  ['Count triples', 'SELECT (COUNT(*) AS ?triples) WHERE { ?s ?p ?o }'],
  ['Integrated polymers and names', `PREFIX pm: <https://kastle-lab.org/polymodo/lod/ontology#>
SELECT ?polymer ?name WHERE {
  ?polymer a pm:Polymer ; pm:hasName ?name .
} LIMIT 100`],
  ['Integrated data by type', `SELECT ?type (COUNT(DISTINCT ?subject) AS ?count) WHERE {
  ?subject a ?type .
} GROUP BY ?type ORDER BY DESC(?count) LIMIT 100`],
  ['Ask about classes', `${prefixes}
ASK { ?class rdf:type owl:Class }`]
];
const $ = id => document.getElementById(id);
const editor = $('query');
const select = $('examples');
let worker;
for (const source of querySources) {
  const label = document.createElement('label');
  const checkbox = document.createElement('input');
  checkbox.type = 'checkbox';
  checkbox.value = source.id;
  checkbox.checked = Boolean(source.checked);
  label.append(checkbox, ' ' + source.label + ' ');
  const link = document.createElement('a');
  link.href = source.path;
  link.textContent = 'Download';
  label.append(link);
  $('source-options').append(label);
}
for (const [index, [name]] of examples.entries()) {
  const option = document.createElement('option');
  option.value = index;
  option.textContent = name;
  select.append(option);
}
function loadExample() {
  const [name, query] = examples[Number(select.value)];
  editor.value = query;
  const sourceId = name.startsWith('Integrated ') ? 'combined' : 'ontology';
  for (const input of document.querySelectorAll('#source-options input')) input.checked = input.value === sourceId;
}
select.addEventListener('change', loadExample);
loadExample();

function finish() {
  if (worker) worker.terminate();
  worker = undefined;
  $('run').disabled = false;
  $('cancel').disabled = true;
}
function showTerm(term) {
  if (!term) return document.createTextNode('');
  if (term.termType === 'NamedNode' && /^https?:\/\//i.test(term.value)) {
    const a = document.createElement('a');
    a.href = term.value;
    a.textContent = term.value;
    a.target = '_blank';
    a.rel = 'noopener noreferrer';
    return a;
  }
  let value = term.value;
  if (term.termType === 'BlankNode') value = '_:' + value;
  if (term.language) value += '@' + term.language;
  return document.createTextNode(value);
}
function render(message) {
  const target = $('results');
  if (message.kind === 'boolean') {
    target.textContent = String(message.value);
    $('status').textContent = 'Query completed.';
    return;
  }
  if (message.kind === 'quads') {
    const pre = document.createElement('pre');
    pre.textContent = message.rows.join('\n');
    target.append(pre);
  } else {
    const table = document.createElement('table');
    const head = table.createTHead().insertRow();
    for (const name of message.variables) {
      const th = document.createElement('th');
      th.textContent = '?' + name;
      head.append(th);
    }
    const body = table.createTBody();
    for (const row of message.rows) {
      const tr = body.insertRow();
      for (const name of message.variables) tr.insertCell().append(showTerm(row[name]));
    }
    target.append(table);
  }
  $('status').textContent = message.rows.length + ' result(s)' + (message.truncated ? ' shown (display limit reached)' : '') + '.';
}
function run() {
  if (worker || !editor.value.trim()) return;
  const sources = [...document.querySelectorAll('#source-options input:checked')].map(input => input.value);
  if (!sources.length) {
    $('status').textContent = 'Select at least one data source.';
    return;
  }
  $('results').replaceChildren();
  $('status').textContent = 'Loading selected sources and running query…';
  $('run').disabled = true;
  $('cancel').disabled = false;
  worker = new Worker('worker.js');
  worker.onmessage = ({ data }) => {
    if (data.error) $('status').textContent = 'Query failed: ' + data.error;
    else render(data);
    finish();
  };
  worker.onerror = event => {
    $('status').textContent = 'Query worker failed: ' + event.message;
    finish();
  };
  worker.postMessage({ query: editor.value, sources });
}
$('run').addEventListener('click', run);
$('cancel').addEventListener('click', () => {
  finish();
  $('status').textContent = 'Query cancelled.';
});
editor.addEventListener('keydown', event => {
  if ((event.ctrlKey || event.metaKey) && event.key === 'Enter') {
    event.preventDefault();
    run();
  }
});
