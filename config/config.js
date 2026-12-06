const baseConfig = require('./config.example.js');
const workers = Number(process.env.CPAD_MAX_WORKERS) || 1;

module.exports = {
  ...baseConfig,
  maxWorkers: {core: workers, storage: workers, http: workers, 'storage-http': workers},
  defaultStorageLimit: 250 * 1024 * 1024,
  logPath: false,
  logToStdout: true,
  installMethod: 'docker',
};
