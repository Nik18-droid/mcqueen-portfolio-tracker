// usage: node render.js preview t1,t2,...   |  node render.js video out.mp4
const { chromium } = require('playwright');
const { spawn } = require('child_process');
(async () => {
  const [mode, arg] = process.argv.slice(2);
  const b = await chromium.launch();
  const pg = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  await pg.goto('file://' + __dirname + '/ad.html');
  await pg.waitForTimeout(800);
  if (mode === 'preview') {
    for (const t of arg.split(',').map(Number)) {
      await pg.evaluate(t => render(t), t);
      await pg.screenshot({ path: `prev/p_${t}.jpg`, type: 'jpeg', quality: 80 });
    }
  } else {
    const fps = 30, N = 30 * fps;
    const ff = spawn('ffmpeg', ['-y', '-f', 'image2pipe', '-framerate', String(fps), '-c:v', 'mjpeg', '-i', '-',
      '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', '-preset', 'medium', arg], { stdio: ['pipe', 'ignore', 'inherit'] });
    for (let i = 0; i < N; i++) {
      await pg.evaluate(t => render(t), i / fps);
      const buf = await pg.screenshot({ type: 'jpeg', quality: 92 });
      if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
      if (i % 150 === 0) console.error('frame', i);
    }
    ff.stdin.end();
    await new Promise(r => ff.on('close', r));
  }
  await b.close();
})();
