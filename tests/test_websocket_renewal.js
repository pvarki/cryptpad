const assert = require('node:assert/strict');
const {hash} = require('node:crypto');
const fs = require('node:fs/promises');
const {mock} = require('node:test');
const {WebSocket} = require('ws');
const Netflux = require('./www/components/netflux-websocket/netflux-client');
const Channel = require('./src/common/events-channel');
const {mkEvent} = require('./src/common/common-util');

function checkRetryDelay() {
  const sockets = [];
  mock.timers.enable({apis: ['setTimeout', 'setInterval']});
  Netflux.connect('ws://test.invalid', () => {
    const socket = {};
    sockets.push(socket);
    return socket;
  });
  sockets[0].onmessage({data: JSON.stringify([0, '', 'IDENT', 'test-connection'])});
  sockets[0].onclose({code: 1012});
  mock.timers.tick(0);
  assert.equal(sockets.length, 2);
  // The next handshake closed before identification. It must keep the original backoff.
  sockets[1].onclose({code: 1012});
  mock.timers.tick(6999);
  assert.equal(sockets.length, 2);
  mock.timers.tick(1);
  assert.equal(sockets.length, 3);
  mock.timers.reset();
}

async function checkBrowserWorker() {
  const file = './www/common/worker.bundle.min.js';
  const asset = await fetch('http://127.0.0.1:3000/common/worker.bundle.min.js');
  assert.equal(asset.status, 200);
  assert.equal(hash('sha256', Buffer.from(await asset.arrayBuffer())), hash('sha256', await fs.readFile(file)));

  let opened;
  let closed;
  const resumed = Promise.withResolvers();
  globalThis.WebSocket = class extends WebSocket {
    constructor(url) {
      super(url);
      this.once('message', raw => {
        assert.equal(JSON.parse(raw)[2], 'IDENT');
        if (opened) resumed.resolve(Date.now());
        else opened = Date.now();
      });
      this.once('close', code => {
        assert.equal(code, 1012);
        closed = Date.now();
      });
    }
  };
  const worker = require(file).store;
  const incoming = mkEvent();
  worker.onMessage(data => {
    if (data !== 'STORE_READY') incoming.fire({data, origin: ''});
  });
  worker.init({
    ApiConfig: {httpUnsafeOrigin: 'http://127.0.0.1:3000', websocketPath: 'ws://127.0.0.1:3000/cryptpad_websocket'},
    AppConfig: require('./customize/application_config'), Broadcast: {}, Messages: {},
  });
  const channel = await new Promise(resolve => Channel.create(incoming, msg => worker.query(msg), resolve));
  channel.query('CONNECT', {noDrive: true, requires: 'pad'}, () => {});
  const renewed = await resumed.promise;
  assert.ok(closed - opened >= 58_000 && closed - opened < 62_000);
  assert.ok(renewed - closed < 3000);
  console.log(`The browser worker renewed after ${closed - opened} ms and reconnected in ${renewed - closed} ms.`);
}

checkRetryDelay();
setTimeout(() => { throw new Error('Timed out waiting for the browser worker to reconnect'); }, 73_000);
checkBrowserWorker().then(() => process.exit(0), err => { console.error(err); process.exit(1); });
