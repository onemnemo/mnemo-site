/* Small Markdown reader for the docs and guides.
   Supports: front matter, ## and ### headings, paragraphs, **bold**, *italic*, `code`, [links](url),
   images, ordered and unordered lists, tables, footnotes ([^1] and [^1]: text),
   ``` code blocks, "> " callouts, ":::aside" side notes and "::chart name" components.
   The same files can later be read by Astro without changes. */
(() => {
  const esc = s => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');

  function inline(s, notes) {
    s = esc(s);
    s = s.replace(/`([^`]+)`/g, '<code>$1</code>');
    s = s.replace(/!\[([^\]]*)\]\(([^)\s]+)\)/g, '<img src="$2" alt="$1" loading="lazy">');
    s = s.replace(/\[\^([\w-]+)\]/g, (m, id) => {
      if (!notes.order.includes(id)) notes.order.push(id);
      const n = notes.order.indexOf(id) + 1;
      return `<sup class="fn-ref"><a href="#fn-${id}" id="ref-${id}">${n}</a></sup>`;
    });
    s = s.replace(/\[([^\]]+)\]\(([^)\s]+)\)/g, '<a href="$2">$1</a>');
    s = s.replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>');
    s = s.replace(/(^|[^*])\*([^*\s][^*]*)\*/g, '$1<em>$2</em>');
    s = s.replace(/ › /g, ' › ');
    return s;
  }

  function frontMatter(text) {
    const meta = {};
    const m = text.match(/^---\n([\s\S]*?)\n---\n?/);
    if (!m) return [meta, text];
    m[1].split('\n').forEach(line => {
      const i = line.indexOf(':');
      if (i > 0) meta[line.slice(0, i).trim()] = line.slice(i + 1).trim();
    });
    return [meta, text.slice(m[0].length)];
  }

  function parse(text) {
    const [meta, body] = frontMatter(text.replace(/\r\n/g, '\n'));
    const notes = { order: [], text: {} };
    const asides = [];
    const lines = body.split('\n');
    const out = [];
    const slug = s => s.toLowerCase().replace(/<[^>]+>/g, '').replace(/[^\w\s-]/g, '').trim().replace(/\s+/g, '-');
    let i = 0;

    // footnote definitions first, so numbering follows the order they are referenced in
    for (let k = lines.length - 1; k >= 0; k--) {
      const f = lines[k].match(/^\[\^([\w-]+)\]:\s*(.*)$/);
      if (f) { notes.text[f[1]] = f[2]; lines.splice(k, 1); }
    }

    while (i < lines.length) {
      const line = lines[i];
      if (!line.trim()) { i++; continue; }

      let m;
      if (line.startsWith('```')) {
        const buf = []; i++;
        while (i < lines.length && !lines[i].startsWith('```')) buf.push(lines[i++]);
        i++;
        out.push(`<pre><code>${esc(buf.join('\n'))}</code></pre>`); continue;
      }
      if ((m = line.match(/^(#{2,3})\s+(.*)$/))) {
        const lvl = m[1].length, t = inline(m[2], notes);
        out.push(`<h${lvl} id="${slug(t)}">${t}</h${lvl}>`); i++; continue;
      }
      if ((m = line.match(/^::chart\s+([\w-]+)/))) { out.push(`<figure class="md-chart" data-chart="${m[1]}"></figure>`); i++; continue; }
      if (line.startsWith(':::aside')) {
        const buf = []; i++;
        while (i < lines.length && !lines[i].startsWith(':::')) buf.push(lines[i++]);
        i++;
        asides.push(inline(buf.join(' ').trim(), notes));
        out.push(`<span class="aside-anchor" data-aside="${asides.length - 1}"></span>`);
        continue;
      }
      if (line.startsWith('>')) {
        const buf = [];
        while (i < lines.length && lines[i].startsWith('>')) buf.push(lines[i++].replace(/^>\s?/, ''));
        out.push(`<div class="callout"><p>${inline(buf.join(' '), notes)}</p></div>`); continue;
      }
      if (/^\|/.test(line)) {
        const rows = [];
        while (i < lines.length && /^\|/.test(lines[i])) rows.push(lines[i++]);
        const cells = r => r.replace(/^\||\|$/g, '').split('|').map(c => c.trim());
        const head = cells(rows[0]), bodyRows = rows.slice(2).map(cells);
        out.push(`<div class="table-wrap"><table><thead><tr>${head.map(h => `<th>${inline(h, notes)}</th>`).join('')}</tr></thead><tbody>${
          bodyRows.map(r => `<tr>${r.map((c, k) => `<td${k === 0 ? ' class="first"' : ''}>${inline(c, notes)}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`);
        continue;
      }
      if (/^\d+\.\s/.test(line) || /^[-*]\s/.test(line)) {
        const ordered = /^\d+\./.test(line), items = [];
        while (i < lines.length && (ordered ? /^\d+\.\s/ : /^[-*]\s/).test(lines[i])) items.push(lines[i++].replace(/^(\d+\.|[-*])\s+/, ''));
        const tag = ordered ? 'ol' : 'ul';
        out.push(`<${tag}>${items.map(t => `<li>${inline(t, notes)}</li>`).join('')}</${tag}>`); continue;
      }
      // A paragraph always takes at least this line, so a line nothing else understands
      // (such as an unknown "::" directive) is shown as text instead of stopping the loop.
      const buf = [lines[i++]];
      while (i < lines.length && lines[i].trim() && !/^(#{2,3}\s|>|\||\d+\.\s|[-*]\s|::|```)/.test(lines[i])) buf.push(lines[i++]);
      out.push(`<p>${inline(buf.join(' '), notes)}</p>`);
    }

    const footnotes = notes.order.map((id, k) => ({ id, n: k + 1, html: inline(notes.text[id] || '', { order: [], text: {} }) }));
    const words = body.replace(/[^\w\s]/g, ' ').split(/\s+/).filter(Boolean).length;
    return { meta, html: out.join('\n'), footnotes, asides, words };
  }

  async function load(path) {
    const r = await fetch(path, { cache: 'no-cache' });
    if (!r.ok) throw new Error(r.status);
    return r.text();
  }

  const date = iso => {
    const d = new Date(iso + 'T12:00:00');
    return isNaN(d) ? iso : d.toLocaleDateString('en-GB', { day: 'numeric', month: 'long', year: 'numeric' });
  };

  window.MnemoMD = { parse, load, date };
})();
