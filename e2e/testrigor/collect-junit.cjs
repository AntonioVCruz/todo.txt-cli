// CLI upload runs can omit report generation; collect from its documented endpoint.
const fs = require('node:fs');
const path = require('node:path');

(async () => {
  const [suite, requestedRun, destination] = process.argv.slice(2);
  let run = requestedRun;
  if (!/^[A-Za-z0-9_-]+$/.test(suite || '') || !/^[A-Za-z0-9_-]+$/.test(run || '') || !destination) {
    throw new Error('Expected suite ID, run ID and JUnit destination');
  }
  const token = process.env.TESTRIGOR_API_KEY;
  if (!token) throw new Error('Missing testRigor credential');
  if (run === '-') {
    if (!process.env.SOURCE_BRANCH) throw new Error('Missing branch for serialized run lookup');
    const statusUrl = new URL(`https://app.testrigor.com/api/v1/apps/${suite}/status`);
    statusUrl.searchParams.set('branchName', process.env.SOURCE_BRANCH);
    const status = await fetch(statusUrl, {headers: {'auth-token': token, Accept: 'application/json'}});
    if (![200, 229, 230].includes(status.status)) throw new Error(`Run lookup returned HTTP ${status.status}`);
    const data = await status.json();
    const match = new RegExp(`/(?:test-suites|suites)/${suite}/runs/([A-Za-z0-9_-]+)`).exec(data.detailsUrl || '');
    if (!match) throw new Error('Run lookup did not identify a suite run');
    run = match[1];
  }
  fs.mkdirSync(path.dirname(destination), {recursive: true});
  fs.writeFileSync(path.join(path.dirname(destination), 'run.json'), JSON.stringify({suite, run, branch: process.env.SOURCE_BRANCH, source_commit: process.env.SOURCE_COMMIT}, null, 2));
  const url = `https://api2.testrigor.com/api/v1/apps/${suite}/runs/${run}/junit_report`;
  for (let attempt = 0; attempt < 12; attempt++) {
    const response = await fetch(url, {headers: {'auth-token': token, Accept: 'application/json'}});
    if (response.status === 200) {
      if (!(response.headers.get('content-type') || '').startsWith('application/xml')) {
        throw new Error('JUnit endpoint returned a non-XML response');
      }
      const xml = (await response.text()).replaceAll(token, '[REDACTED]');
      fs.mkdirSync(path.dirname(destination), {recursive: true});
      fs.writeFileSync(destination, xml);
      console.log('JUnit report collected');
      return;
    }
    if (response.status !== 228) throw new Error(`JUnit endpoint returned HTTP ${response.status}`);
    await new Promise(resolve => setTimeout(resolve, 5000));
  }
  throw new Error('JUnit generation did not finish within one minute');
})().catch(error => { console.error(error.message); process.exitCode = 1; });
