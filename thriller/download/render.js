const { chromium } = require('playwright');
const jobs = require(__dirname + '/jobs.json');
const fs = require('fs');
(async () => {
  const b = await chromium.launch();
  for (const j of jobs) {
    const pg = await b.newPage();
    await pg.goto('file://' + j.html);
    await pg.pdf({ path: j.pdf, format: 'A4', displayHeaderFooter: true, headerTemplate: '<div></div>',
      footerTemplate: j.footer, margin: { top: '20mm', bottom: '18mm', left: '18mm', right: '18mm' }, printBackground: true });
    fs.unlinkSync(j.html); console.log('pdf', j.pdf);
  }
  await b.close();
})();
