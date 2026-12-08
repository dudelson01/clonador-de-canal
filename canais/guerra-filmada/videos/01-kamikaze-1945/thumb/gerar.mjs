// Gera thumb.png (1280x720) a partir de thumb.html. Uso: node thumb/gerar.mjs  (rodar dentro da pasta do vídeo)
import { createRequire } from 'node:module';
const require = createRequire(import.meta.url);
let chromium; try { ({ chromium } = require('playwright')); } catch (e) { ({ chromium } = await import('playwright')); }
import path from 'node:path';
const dir = path.dirname(new URL(import.meta.url).pathname);
const b = await chromium.launch();
const p = await b.newPage({ viewport: { width: 1280, height: 720 }, deviceScaleFactor: 1 });
await p.goto('file://' + path.join(dir, 'thumb.html'));
await p.evaluate(() => document.fonts.ready);
await p.waitForTimeout(500);
await p.screenshot({ path: path.join(dir, 'thumb.png') });
await b.close();
console.log('ok thumb.png');
