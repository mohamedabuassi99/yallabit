import puppeteer from 'puppeteer-core';
import { spawn } from 'node:child_process';
import { mkdirSync } from 'node:fs';
import { pathToFileURL } from 'node:url';
import { findChrome } from './chrome.mjs';
mkdirSync('stills', { recursive: true });
// node render.mjs [scene.html] [dur] [out.mp4] [video|still t…]
const [,, SCENE='scene.html', D='48', OUT='video.mp4', mode='video', ...times] = process.argv;
const FPS=30, DUR=+D;
const exe = findChrome(); if (!exe) { console.error('✖ Chrome/Chromium/Edge not found. Install Chrome or set CHROME=/path/to/chrome'); process.exit(1); }
const b = await puppeteer.launch({executablePath:exe, headless:'new', args:['--allow-file-access-from-files','--force-color-profile=srgb']});
const p = await b.newPage();
await p.setViewport({width:1080,height:1920,deviceScaleFactor:1});
await p.goto(pathToFileURL(SCENE).href,{waitUntil:'load'});
await p.evaluate(async()=>{await document.fonts.ready; await Promise.all([...document.images].map(i=>i.decode().catch(()=>{})));});
const seek = t => p.evaluate(ms=>{for(const a of document.getAnimations()){a.pause();a.currentTime=ms;}}, t*1000);
if (mode==='still') {
  for (const t of times) { await seek(+t); await p.screenshot({path:`stills/${SCENE.replace('.html','')}-t${t}.jpg`,type:'jpeg',quality:80}); }
} else {
  const ff = spawn('ffmpeg',['-y','-loglevel','error','-f','image2pipe','-framerate',String(FPS),'-c:v','mjpeg','-i','-','-c:v','libx264','-pix_fmt','yuv420p','-crf','17','-preset','medium','-r',String(FPS),OUT],{stdio:['pipe','inherit','inherit']});
  for (let f=0; f<FPS*DUR; f++) {
    await seek(f/FPS);
    const buf = await p.screenshot({type:'jpeg',quality:95});
    if (!ff.stdin.write(buf)) await new Promise(r=>ff.stdin.once('drain',r));
    if (f%150===0) console.log('frame',f);
  }
  ff.stdin.end(); await new Promise(r=>ff.on('close',r));
}
await b.close();
