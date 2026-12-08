module.exports = {
  public: {
    origin: process.env.CRYPTPAD_PUBLIC_ORIGIN || 'https://cryptpad.localhost:8443',
    sandboxOrigin: process.env.CRYPTPAD_SANDBOX_ORIGIN || 'https://sandbox.cryptpad.localhost:8443',
    httpHost: '0.0.0.0',
    httpPort: 3000,
    // A WebSocket on a host without a TLS client certificate request (WebKitGTK cannot answer one)
    externalWebsocketURL: process.env.CRYPTPAD_WEBSOCKET_URL || undefined,
  },
  front: [{host: '127.0.0.1', port: 3010}],
  core: [{host: '127.0.0.1', port: 3020}],
  storage: [{host: '127.0.0.1', port: 3030, wsPort: 3040}],
};
