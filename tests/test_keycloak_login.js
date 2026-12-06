const assert = require('node:assert/strict');
const fs = require('node:fs/promises');
const {setTimeout: delay} = require('node:timers/promises');
const {promisify} = require('node:util');
const nacl = require('tweetnacl/nacl-fast');
const {list: [provider]} = require('./config/sso');
const {TYPES: {oidc}} = require('./lib/plugins/sso/sso-utils');
const Block = require('./src/common/outer/login-block');

async function login() {
  const {CRYPTPAD_PUBLIC_ORIGIN, CPAD_SSO_ISSUER, SMOKE_PASSWORD} = process.env;
  const server = 'http://127.0.0.1:3000';
  const config = await (await fetch(server + '/api/config')).text();
  assert.match(config, /"restrictRegistration":\s*true/);
  const restricted = {error: 'E_RESTRICTED', errorCode: 'E_RESTRICTED'};
  const publicKey = Buffer.from(nacl.sign.keyPair().publicKey).toString('base64');
  for (const command of ['WRITE_BLOCK', 'TOTP_WRITE_BLOCK']) {
    const response = await fetch(server + '/api/auth', {
      method: 'POST', headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({command, publicKey, content: {publicKey}}),
    });
    assert.equal(response.status, 403);
    assert.deepEqual(await response.json(), restricted);
  }

  // The checkup page uses this callback to recognize a closed registration and clean up.
  const command = await fetch(server + '/common/outer/http-command.js');
  assert.equal(command.status, 200);
  assert.equal(await command.text(), await fs.readFile('./src/common/outer/http-command.js', 'utf8'));
  Block.setCustomize({ApiConfig: {httpUnsafeOrigin: server, websocketPath: '/cryptpad_websocket'}});
  const blockKeys = Block.genkeys(nacl.randomBytes(64));
  const [status, details] = await new Promise(resolve => {
    Block.writeLoginBlock({blockKeys, content: {}}, (error, data) => resolve([error, data]));
  });
  assert.equal(status, 403);
  assert.deepEqual(details, restricted);

  const discovery = CPAD_SSO_ISSUER + '/.well-known/openid-configuration';
  for (let attempt = 0; attempt < 60; attempt++) {
    const response = await fetch(discovery).catch(() => undefined);
    if (response?.ok) break;
    await delay(1000);
  }

  const env = {httpUnsafeOrigin: CRYPTPAD_PUBLIC_ORIGIN, Log: {verbose() {}, debug() {}, error: console.error}};
  const request = await promisify(oidc.auth)(env, provider);
  const authorization = new URL(request.url);
  assert.equal(authorization.origin + authorization.pathname, CPAD_SSO_ISSUER + '/protocol/openid-connect/auth');
  assert.equal(authorization.searchParams.get('redirect_uri'), CRYPTPAD_PUBLIC_ORIGIN + '/ssoauth');
  assert.equal(authorization.searchParams.get('code_challenge_method'), 'S256');
  assert.ok(request.nonce);

  const page = await fetch(authorization, {redirect: 'manual'});
  assert.equal(page.status, 200);
  const form = (await page.text()).match(/<form\b[^>]*id="kc-form-login"[^>]*action="([^"]+)"/);
  assert.ok(form, 'Keycloak login form');
  const cookie = page.headers.getSetCookie().map(value => value.split(';')[0]).join('; ');
  const completed = await fetch(form[1].replace(/&amp;/g, '&'), {
    method: 'POST', redirect: 'manual', headers: {cookie},
    body: new URLSearchParams({username: 'smoke', password: SMOKE_PASSWORD}),
  });
  assert.equal(completed.status, 302);
  const callback = new URL(completed.headers.get('location'));
  assert.equal(callback.origin + callback.pathname, CRYPTPAD_PUBLIC_ORIGIN + '/ssoauth');
  assert.ok(callback.searchParams.has('code'));
  const identity = await promisify(oidc.authCb)(
    env, provider, {code: request.token, nonce: request.nonce}, callback.toString(), {},
  );
  assert.equal(identity.name, 'smoke');
  assert.ok(identity.id);
  console.log('Keycloak issued a verified identity to the packaged CryptPad SSO client.');
}
login().catch(err => { console.error(err); process.exitCode = 1; });
