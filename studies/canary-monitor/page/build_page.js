// Builds canary-monitor.html from template.html and the pinned public picture.
// Usage: node build_page.js
'use strict';
const fs = require('fs');
const path = require('path');
const crypto = require('crypto');

const PICTURE = '<checkout>/.cache/sightcircuit/evaluation/darknet-horses.jpg';
const PINNED = 'c8f0a677a1356569e2ce71d2fa88c1030c0ae57ecf5e14170e02d9a86a20dcb4';
const dir = __dirname;

const bytes = fs.readFileSync(PICTURE);
const hash = crypto.createHash('sha256').update(bytes).digest('hex');
if (hash !== PINNED) throw new Error(`picture hash ${hash} != pinned ${PINNED}`);

const template = fs.readFileSync(path.join(dir, 'template.html'), 'utf8');
const b64 = bytes.toString('base64').replace(/.{1,120}/g, '$&\n');
const marker = '__PICTURE_BASE64__';
if (template.split(marker).length !== 2) throw new Error('template must hold the marker once');
const html = template.replace(marker, '\n' + b64);
fs.writeFileSync(path.join(dir, 'canary-monitor.html'), html);
console.log(`wrote canary-monitor.html (${html.length} bytes), picture ${bytes.length} bytes, sha256 ${hash}`);
