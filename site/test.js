// The test of the static site, in Chromium: build it (site/build.py),
// serve its folder (`python3 -m http.server 8091 -d <outdir>`), then
// `node site/test.js [dir for screenshots]`.
const { chromium } = require('playwright');
const BASE = process.env.URL || 'http://127.0.0.1:8091';
const SHOTS = process.argv[2];
let fails = 0;
const check = (name, got, exp) => {
    const ok = JSON.stringify(got) === JSON.stringify(exp);
    if (!ok) fails++;
    console.log((ok ? 'ok  ' : 'FAIL') + ' ' + name + (ok ? '' : ' : got ' + JSON.stringify(got) + ', expected ' + JSON.stringify(exp)));
};
(async () => {
    const b = await chromium.launch();
    const p = await b.newPage({ viewport: { width: 1400, height: 700 } });
    const errs = [];
    p.on('pageerror', e => errs.push(e.message));
    const open = async (name) => {
        await p.goto(BASE + '/atmos/guide/' + name + '/');
        await p.waitForFunction(() => document.getElementById('text').dataset.step === '1');
    };

    // atmos (text): step 1 runs as it is, and prints what its .out says
    await open('atmos');
    check('atmos: the steps (one per program of the guide)', await p.locator('#step option').count(), 8);
    check('atmos: a step as "1. Title"', (await p.locator('#step option').first().textContent()).startsWith('1. '), true);
    await p.click('#run');
    const fr = p.frameLocator('#runner');
    await fr.locator('#end').waitFor({ state: 'visible', timeout: 15000 });
    const out = await fr.locator('#out').textContent();
    check('atmos: step 1 printed something', out.trim().length > 0, true);
    // an edited program goes to the compile server (run.cgi), and runs
    await p.fill('#code', 'print "edited"');
    await p.click('#run');
    await p.waitForFunction(() => (document.getElementById('runner').getAttribute('src') || '').startsWith('run/'), null, { timeout: 120000 });
    await fr.locator('#end').waitFor({ state: 'visible', timeout: 15000 });
    check('atmos: an edited program runs', (await fr.locator('#out').textContent()).trim(), 'edited');
    // an error of the compiler goes to the log
    await p.fill('#code', 'val x = \n');
    await p.click('#run');
    await p.waitForFunction(() => document.getElementById('log').textContent !== '', null, { timeout: 120000 });
    check('atmos: an error of the compiler', [(await p.textContent('#log')).includes('main.atm'), await p.getAttribute('#log', 'class')], [true, 'error']);
    // native code is refused (it could read files of the host)
    await p.fill('#code', '`printf("x");`\n');
    await p.click('#run');
    await p.waitForFunction(() => document.getElementById('log').textContent.includes('native'), null, { timeout: 30000 });
    check('atmos: native code refused', await p.getAttribute('#log', 'class'), 'error');
    // reset gives the guide's program back, and Run shows it again
    await p.click('#reset');
    await p.waitForFunction(() => document.getElementById('code').value !== 'print "x"');
    await p.click('#run');
    await p.waitForFunction(() => document.getElementById('log').textContent === '');
    check('atmos: reset then run', await p.getAttribute('#log', 'class') === 'error', false);

    // hello (the example of the landing): runs, two exercises, and its
    // link to birds opens birds in the same page
    await open('hello');
    check('hello: three steps', await p.locator('#step option').count(), 3);
    check('hello: two exercises', await p.locator('#text h3:has-text("Exercises") + ol > li').count(), 2);
    check('hello: the mode', await p.inputValue('#mode'), 'text');
    check('hello: the mode is not shown in a guide', await p.isHidden('#mode'), true);
    check('hello: the title of the window', await p.title(), 'Try Atmos');
    check('hello: the steps as "1. Title"', await p.locator('#step option').allTextContents(), ['1. Ticks', '2. Drag, click, or cancel', '3. Next']);
    // the columns are dragged by their borders
    const w0 = (await p.locator('#text').boundingBox()).width;
    const g = await p.locator('#grip-a').boundingBox();
    await p.mouse.move(g.x + g.width/2, g.y + 100);
    await p.mouse.down();
    await p.mouse.move(g.x + g.width/2 + 120, g.y + 100, { steps: 5 });
    await p.mouse.up();
    const w1 = (await p.locator('#text').boundingBox()).width;
    check('hello: the text column was widened by dragging', Math.abs(w1 - (w0 + 120)) < 4, true);
    check('hello: the logo goes to the landing', [new URL(await p.locator('#home').evaluate(a => a.href)).pathname, await p.locator('#home img').evaluate(i => i.naturalWidth > 0)], ['/', true]);
    check('hello: the guides, in order', await p.locator('#guides option').evaluateAll(os => os.map(o => o.value)), ['hello', 'atmos', 'pico', 'birds', 'rocks']);
    await p.click('#run');
    await fr.locator('#end').waitFor({ state: 'visible', timeout: 15000 });
    check('hello: the output', (await fr.locator('#out').textContent()).trim().split('\n'), ['Tick 0', 'Tick 1', 'Tick 2', 'Tick 3', 'Tick 4', 'Bye!']);
    // an exercise: edit the program of the step, and run it
    await p.fill('#code', (await p.inputValue('#code')).replace('Tick', 'Tock'));
    await p.click('#run');
    await p.waitForFunction(() => (document.getElementById('runner').getAttribute('src') || '').startsWith('run/'), null, { timeout: 120000 });
    await fr.locator('#end').waitFor({ state: 'visible', timeout: 15000 });
    check('hello: the exercise runs', (await fr.locator('#out').textContent()).trim().split('\n')[0], 'Tock 0');
    check('hello: no hourglass after', await p.isHidden('#busy'), true);
    // a program with letters out of ASCII (it goes in base64, as UTF-8)
    await p.fill('#code', 'print "Olá, açaí!"');
    await p.click('#run');
    await p.waitForFunction(() => (document.getElementById('runner').getAttribute('src') || '').startsWith('run/'), null, { timeout: 120000 });
    await fr.locator('#end').waitFor({ state: 'visible', timeout: 15000 });
    check('hello: UTF-8', (await fr.locator('#out').textContent()).trim(), 'Olá, açaí!');
    // Stop ends the program
    await p.click('#run');
    await fr.locator('#out').waitFor();
    await p.click('#stop');
    await p.waitForFunction(() => document.getElementById('runner').getAttribute('src') === 'about:blank');
    check('hello: stop', await p.getAttribute('#runner', 'src'), 'about:blank');

    // step 2 is in the mode pico: a canvas
    await p.selectOption('#step', '2');
    await p.waitForFunction(() => document.getElementById('text').dataset.step === '2');
    check('hello: step 2 in the mode pico', await p.inputValue('#mode'), 'pico');
    await p.click('#run');
    await fr.locator('canvas').waitFor({ timeout: 20000 });
    check('hello: step 2 has a canvas', await fr.locator('canvas').count(), 1);
    // step 3 is in the mode text again, and offers the next guides
    await p.selectOption('#step', '3');
    await p.waitForFunction(() => document.getElementById('text').dataset.step === '3');
    check('hello: step 3 in the mode text', await p.inputValue('#mode'), 'text');
    check('hello: step 3 offers the guides', await p.locator('#text a').evaluateAll(as => as.map(a => new URL(a.href).pathname)),
          ['/atmos/guide/atmos/', '/atmos/guide/pico/', '/atmos/guide/birds/', '/atmos/guide/rocks/']);
    await p.click('#text a:has-text("Birds")');
    await p.waitForFunction(() => document.getElementById('text').dataset.step === '1');
    check('hello: the link to birds', new URL(p.url()).pathname, '/atmos/guide/birds/');

    // the choice of guide opens another one
    await p.selectOption('#guides', 'atmos');
    await p.waitForURL(/guide\/atmos\/$/);
    await p.waitForFunction(() => document.getElementById('text').dataset.step === '1');
    check('guides: the choice opens the guide', await p.inputValue('#guides'), 'atmos');

    // birds (pico): a canvas appears in the runner
    await open('birds');
    check('birds: the steps', await p.locator('#step option').count(), 11);
    check('birds: no number twice', await p.locator('#step option').first().textContent(), '1. A task');
    await p.selectOption('#step', '3');
    await p.waitForFunction(() => document.getElementById('text').dataset.step === '3');
    await p.click('#run');
    await fr.locator('canvas').waitFor({ timeout: 20000 });
    await p.waitForTimeout(1500);
    if (SHOTS) await p.screenshot({ path: SHOTS + '/site-birds-3.png' });
    check('birds: step 3 has a canvas', await fr.locator('canvas').count(), 1);
    // an edited step of birds: compiled with the images of the guide
    await p.fill('#code', (await p.inputValue('#code')).replace('loop i in (1,5)', 'loop i in (1,3)'));
    await p.click('#run');
    await p.waitForFunction(() => (document.getElementById('runner').getAttribute('src') || '').startsWith('run/'), null, { timeout: 180000 });
    await fr.locator('canvas').waitFor({ timeout: 20000 });
    check('birds: an edited step runs', [await fr.locator('canvas').count(), await p.textContent('#log')], [1, '']);
    const box = await fr.locator('canvas').boundingBox(), vp = await p.locator('#runner').boundingBox();
    check('birds: the canvas is centered in x', Math.abs((box.x + box.width/2) - (vp.x + vp.width/2)) < 3, true);
    check('birds: the canvas is near the top', box.y - vp.y >= 4 && box.y - vp.y <= 20, true);

    // pico: the screenshot of step 19 is downloaded by the page
    await open('pico');
    check('pico: the steps', await p.locator('#step option').count(), 19);
    await p.selectOption('#step', '19');
    await p.waitForFunction(() => document.getElementById('text').dataset.step === '19');
    await p.click('#run');
    await fr.locator('canvas').waitFor({ timeout: 20000 });
    await p.waitForTimeout(1500);
    await fr.locator('canvas').click();
    const dl = p.waitForEvent('download', { timeout: 10000 }).catch(() => null);
    await p.keyboard.press('s');
    check('pico: a screenshot is downloaded', (await dl)?.suggestedFilename(), 'picture.png');
    // an edited step of pico: compiled with the files of env-pico (res/)
    await p.selectOption('#step', '5');
    await p.waitForFunction(() => document.getElementById('text').dataset.step === '5');
    await p.fill('#code', (await p.inputValue('#code')).replace('y=20, h=20', 'y=20, h=15'));
    await p.click('#run');
    await p.waitForFunction(() => (document.getElementById('runner').getAttribute('src') || '').startsWith('run/'), null, { timeout: 180000 });
    await fr.locator('canvas').waitFor({ timeout: 20000 });
    check('pico: an edited step runs', [await fr.locator('canvas').count(), await p.textContent('#log')], [1, '']);

    // rocks: the complete game (step 9) starts with Enter
    await open('rocks');
    check('rocks: the steps', await p.locator('#step option').count(), 9);
    await p.selectOption('#step', '9');
    await p.waitForFunction(() => document.getElementById('text').dataset.step === '9');
    await p.click('#run');
    await fr.locator('canvas').waitFor({ timeout: 30000 });
    await p.waitForTimeout(2500);
    await fr.locator('canvas').click();
    await p.keyboard.press('Enter');
    await p.waitForTimeout(1000);
    if (SHOTS) await p.screenshot({ path: SHOTS + '/site-rocks-9.png' });
    check('rocks: step 9 runs', [await fr.locator('canvas').count(), await p.textContent('#log')], [1, '']);

    // the icon, on every kind of page
    for (const page of ['/', '/atmos/guide/atmos/']) {
        await p.goto(BASE + page);
        const href = await p.evaluate(() => { const l = document.querySelector('link[rel~=icon]'); return l && l.href; });
        const r = href && await p.request.get(href);
        check(page + ': the icon', [!!href, r && r.status()], [true, 200]);
    }
    check('/atmos/ goes to the landing', (await (await p.request.get(BASE + '/atmos/')).text()).includes('url=../"'), true);
    check('/favicon.ico', (await p.request.get(BASE + '/favicon.ico')).status(), 200);

    // the landing page and the page of Atmos: every local link and image exists
    for (const page of ['/']) {
        await p.goto(BASE + page);
        const urls = await p.evaluate(() => [...document.querySelectorAll('a[href], img[src], link[rel~=icon]')]
            .map(e => e.href || e.src).filter(u => u.startsWith(location.origin) && !u.includes('/ceu/')));
        const bad = [];
        for (const u of new Set(urls.map(u => u.split('#')[0]))) {
            const r = await p.request.get(u);
            if (r.status() !== 200) bad.push(u.slice(BASE.length) + ' ' + r.status());
        }
        check(page + ': local links', bad, []);
    }
    check('no page error', errs, []);
    console.log(fails ? fails + ' failed' : 'all passed');
    await b.close();
    process.exit(fails ? 1 : 0);
})();
