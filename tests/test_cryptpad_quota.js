const assert = require('node:assert/strict');
const {spawn} = require('node:child_process');
const {randomBytes} = require('node:crypto');
const fs = require('node:fs/promises');
const {setTimeout: delay} = require('node:timers/promises');
const {promisify} = require('node:util');
const {sign} = require('tweetnacl/nacl-fast');
const Netflux = require('netflux-websocket');
const Pinpad = require('./src/common/pinpad');
const padTypes = require('./src/common/pad-types');
const sso = require('./config/sso');

const quota = 250 * 1024 * 1024;

function newKey() {
  const keys = sign.keyPair();
  return {
    edPublic: Buffer.from(keys.publicKey).toString('base64'),
    edPrivate: Buffer.from(keys.secretKey).toString('base64'),
  };
}

// A sparse file exercises the actual blob store's size accounting without an upload.
async function blob(size) {
  const id = randomBytes(24).toString('hex');
  const dir = '/cryptpad/blob/' + id.slice(0, 2);
  await fs.mkdir(dir, {recursive: true});
  const file = await fs.open(dir + '/' + id, 'wx');
  await file.truncate(size);
  await file.close();
  return id;
}

async function check() {
  assert.equal(require('./package.json').version, '2026.10.2');
  assert.equal(require('./lib/plugins/sso/package.json').version, '1.0.0');
  assert.equal(sso.enforced, true);
  assert.equal(sso.list[0].url, process.env.CPAD_SSO_ISSUER);
  assert.equal(sso.list[0].client_id, 'image-test');
  assert.equal(sso.list[0].use_pkce, true);
  assert.equal(sso.list[0].use_nonce, true);

  const adminKey = newKey();
  const decree = ['ADD_ADMIN_KEY', [adminKey.edPublic], 'image-test', Date.now()];
  await fs.appendFile('/cryptpad/data/decrees/decree.ndjson', JSON.stringify(decree) + '\n');

  const server = spawn(process.execPath, ['server.js'], {stdio: 'ignore'});
  let network;
  try {
    let response;
    for (let attempt = 0; attempt < 120; attempt++) {
      if (server.exitCode !== null) throw new Error('CryptPad exited during startup');
      response = await fetch('http://127.0.0.1:3000/api/config').catch(() => undefined);
      if (response?.ok) break;
      await delay(250);
    }
    assert.ok(response?.ok, 'CryptPad serves /api/config');
    const configModule = await response.text();
    const exported = configModule.match(/\breturn (\{[\s\S]*\});/);
    assert.ok(exported, 'The config module returns JSON');
    const config = JSON.parse(exported[1]);
    assert.equal(config.defaultStorageLimit, quota);
    assert.deepEqual(config.sso.list, ['keycloak']);
    padTypes.setCustomize({ApiConfig: config, AppConfig: require('./customize/application_config')});
    for (const type of ['sheet', 'doc', 'presentation']) assert.equal(padTypes.isAvailable(type), false);
    for (const type of ['pad', 'code', 'slide']) assert.equal(padTypes.isAvailable(type), true);

    network = await Netflux.connect('ws://127.0.0.1:3000/cryptpad_websocket');
    const health = await network.join('0'.repeat(34));
    network.historyKeeper = health.members.find(id => id.length === 16);
    await health.leave();
    assert.ok(network.historyKeeper);

    const full = await blob(quota);
    const extra = await blob(1);
    const personal = await promisify(Pinpad.create)(network, newKey());
    const team = await promisify(Pinpad.create)(network, newKey());
    for (const drive of [personal, team]) {
      assert.equal(await promisify(drive.getLimit)(), quota);
      await promisify(drive.pin)([full]);
      assert.equal(await promisify(drive.getFileListSize)(), quota);
      await assert.rejects(promisify(drive.pin)([extra]), err => err === 'E_OVER_LIMIT');
    }

    const admin = await promisify(Pinpad.create)(network, adminKey);
    const set = data => promisify(admin.adminRpc)({cmd: 'ADMIN_DECREE', data});
    await set(['SET_QUOTA', [team.publicKey, {limit: quota + 1, plan: 'custom', note: ''}]]);
    await set(['UPDATE_DEFAULT_STORAGE', [300 * 1024 * 1024]]);
    assert.equal(await promisify(personal.getLimit)(), 300 * 1024 * 1024);
    assert.equal(await promisify(team.getLimit)(), quota + 1);
    await promisify(team.pin)([extra]);
    console.log('Both drive keys enforced the 250 MiB boundary. Global and per-drive overrides worked.');
  } finally {
    if (network) network.disconnect();
    server.kill('SIGTERM');
  }
}

setTimeout(() => { throw new Error('CryptPad image verification timed out'); }, 60_000).unref();
check().then(() => process.exit(0), err => { console.error(err); process.exit(1); });
