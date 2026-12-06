// Finds a Chrome/Chromium/Edge binary on macOS, Linux or Windows. Override with CHROME=/path.
import { existsSync } from 'node:fs';
import { execSync } from 'node:child_process';
export function findChrome() {
  if (process.env.CHROME && existsSync(process.env.CHROME)) return process.env.CHROME;
  const L = process.env.LOCALAPPDATA || '', P = process.env.PROGRAMFILES || 'C:\\Program Files', P86 = process.env['PROGRAMFILES(X86)'] || 'C:\\Program Files (x86)';
  const c = {
    darwin: ['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', '/Applications/Chromium.app/Contents/MacOS/Chromium',
             '/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge', '/Applications/Brave Browser.app/Contents/MacOS/Brave Browser'],
    win32: [`${P}\\Google\\Chrome\\Application\\chrome.exe`, `${P86}\\Google\\Chrome\\Application\\chrome.exe`, `${L}\\Google\\Chrome\\Application\\chrome.exe`,
            `${P86}\\Microsoft\\Edge\\Application\\msedge.exe`, `${P}\\Microsoft\\Edge\\Application\\msedge.exe`],
  }[process.platform] || [];
  for (const p of c) if (existsSync(p)) return p;
  for (const n of ['google-chrome', 'google-chrome-stable', 'chromium', 'chromium-browser', 'microsoft-edge']) {
    try { const p = execSync(`command -v ${n}`, { stdio: ['ignore', 'pipe', 'ignore'] }).toString().trim(); if (p) return p; } catch {}
  }
  return null;
}
