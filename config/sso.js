const registration = require('/cryptpad/data/oidc/registration.json');

if (!process.env.CPAD_SSO_ISSUER || !registration.client_id || !registration.client_secret) {
  throw new Error('CryptPad needs the Keycloak realm issuer and a confidential client registration');
}

module.exports = {
  enabled: true,
  enforced: true,
  cpPassword: false,
  forceCpPassword: false,
  list: [
    {
      name: 'keycloak',
      type: 'oidc',
      url: process.env.CPAD_SSO_ISSUER,
      client_id: registration.client_id,
      client_secret: registration.client_secret,
      username_claim: 'preferred_username',
      id_token_alg: 'RS256',
      use_pkce: true,
      use_nonce: true,
    },
  ],
};
