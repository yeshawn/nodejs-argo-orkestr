#!/usr/bin/env node
const fs = require('fs');
const path = require('path');
const zlib = require('zlib');

const parts = [];
for (let i = 0; i < 4; i++) {
  const f = path.join(__dirname, 'part' + i + '.txt');
  if (!fs.existsSync(f)) {
    console.error('missing resource ' + i);
    process.exit(1);
  }
  parts.push(fs.readFileSync(f, 'utf8').trim());
}
const payload = Buffer.from(parts.join(''), 'base64');
const code = zlib.gunzipSync(payload).toString('utf8');

const m = new module.constructor();
m.filename = path.join(__dirname, 'app.js');
m.paths = module.paths;
m._compile(code, m.filename);
