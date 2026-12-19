importScripts('comunica-browser.js', 'sources.js');

const limit = 1000;
self.onmessage = async ({ data }) => {
  try {
    if (!Array.isArray(data.sources) || !data.sources.length) throw new Error('Select at least one source.');
    const sources = await Promise.all(data.sources.map(async id => {
      const source = querySources.find(item => item.id === id);
      if (!source) throw new Error('Unknown data source.');
      const url = new URL(source.path, self.location.href);
      const response = await fetch(url);
      if (!response.ok) throw new Error('Could not load ' + source.label + ' (' + response.status + ')');
      // Both .ttl and this repository's .owl file contain Turtle.
      return { type: 'serialized', value: await response.text(), mediaType: 'text/turtle', baseIRI: url.href };
    }));
    const engine = new Comunica.QueryEngine();
    const result = await engine.query(data.query, {
      sources,
      fetch: async () => { throw new Error('Remote query sources are disabled in this browser.'); }
    });
    if (result.resultType === 'boolean') {
      self.postMessage({ kind: 'boolean', value: await result.execute() });
    } else if (result.resultType === 'bindings') {
      const metadata = await result.metadata();
      const variables = metadata.variables.map(item => (item.variable || item).value);
      const rows = [];
      let truncated = false;
      for await (const binding of await result.execute()) {
        if (rows.length === limit) { truncated = true; break; }
        const row = {};
        for (const name of variables) {
          const term = binding.get(name);
          if (term) row[name] = { termType: term.termType, value: term.value, language: term.language || '' };
        }
        rows.push(row);
      }
      self.postMessage({ kind: 'bindings', variables, rows, truncated });
    } else if (result.resultType === 'quads') {
      const rows = [];
      let truncated = false;
      for await (const quad of await result.execute()) {
        if (rows.length === limit) { truncated = true; break; }
        const term = t => {
          if (t.termType === 'NamedNode') return '<' + t.value + '>';
          if (t.termType === 'BlankNode') return '_:' + t.value;
          if (t.termType === 'Literal') {
            const suffix = t.language ? '@' + t.language :
              t.datatype && t.datatype.value !== 'http://www.w3.org/2001/XMLSchema#string' ? '^^<' + t.datatype.value + '>' : '';
            return JSON.stringify(t.value) + suffix;
          }
          return '';
        };
        rows.push([quad.subject, quad.predicate, quad.object, quad.graph]
          .filter(t => t.termType !== 'DefaultGraph').map(term).join(' ') + ' .');
      }
      self.postMessage({ kind: 'quads', rows, truncated });
    } else {
      throw new Error('Only read-only query forms are supported.');
    }
  } catch (error) {
    self.postMessage({ error: error.message || String(error) });
  }
};
