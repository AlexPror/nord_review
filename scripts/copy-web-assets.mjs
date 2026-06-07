import { copyFileSync, existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs'
import { dirname, join } from 'node:path'
import { fileURLToPath } from 'node:url'

const root = join(dirname(fileURLToPath(import.meta.url)), '..')
const publicDir = join(root, 'apps/web/public')
mkdirSync(publicDir, { recursive: true })

function copyFileSafe(src, dest) {
  writeFileSync(dest, readFileSync(src))
}

copyFileSafe(join(root, 'brand/logo-nr.svg'), join(publicDir, 'logo-nr.svg'))

const workerCandidates = [
  join(root, 'node_modules/pdfjs-dist/build/pdf.worker.min.mjs'),
  join(root, 'node_modules/pdfjs-dist/build/pdf.worker.mjs'),
]

const workerSrc = workerCandidates.find((p) => existsSync(p))
if (workerSrc) {
  copyFileSafe(workerSrc, join(publicDir, 'pdf.worker.min.mjs'))
  console.log('Copied PDF.js worker to apps/web/public/')
} else {
  console.warn('pdfjs-dist worker not found — run npm install first')
}

console.log('Web public assets ready')
