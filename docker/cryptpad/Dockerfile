ARG NODE_IMAGE=node:22-bookworm-slim@sha256:4f77a690f2f8946ab16fe1e791a3ac0667ae1c3575c3e4d0d4589e9ed5bfaf3d
ARG CRYPTPAD_VERSION=2026.10.2
ARG CRYPTPAD_SSO_VERSION=1.0.0

FROM ghcr.io/pvarki/keycloak-helper-tool:1.1.3-261027@sha256:72f52d3b48e0074f7f2493dee631dab6e41b1ec27e36f1143070fdd2d4287328 AS keycloak-helper

FROM ${NODE_IMAGE} AS build

ARG CRYPTPAD_VERSION
ARG CRYPTPAD_SSO_VERSION

WORKDIR /tmp

RUN apt-get update \
    && apt-get install --no-install-recommends -y ca-certificates curl patch \
    && rm -rf /var/lib/apt/lists/*

RUN curl -fsSL "https://github.com/cryptpad/cryptpad/archive/refs/tags/${CRYPTPAD_VERSION}.tar.gz" -o cryptpad.tar.gz \
    && mkdir -p /src \
    && tar -xzf cryptpad.tar.gz -C /src --strip-components=1

RUN curl -fsSL "https://github.com/cryptpad/sso/archive/refs/tags/${CRYPTPAD_SSO_VERSION}.tar.gz" -o cryptpad-sso.tar.gz \
    && mkdir -p /src/lib/plugins/sso \
    && tar -xzf cryptpad-sso.tar.gz -C /src/lib/plugins/sso --strip-components=1

WORKDIR /src

RUN npm ci --include=dev \
    && npm ci --prefix lib/plugins/sso --omit=dev
COPY docker/cryptpad/recheck-websocket.patch /tmp/recheck-websocket.patch
COPY docker/cryptpad/keycloak-only-registration.patch /tmp/keycloak-only-registration.patch
COPY docker/cryptpad/external-websocket.patch /tmp/external-websocket.patch
RUN patch --batch --fuzz=0 -p1 < /tmp/recheck-websocket.patch \
    && patch --batch --fuzz=0 -p1 < /tmp/keycloak-only-registration.patch \
    && patch --batch --fuzz=0 -p1 < /tmp/external-websocket.patch \
    && npm run api \
    && npm run install:components \
    && npm prune --omit=dev \
    && npm cache clean --force

FROM ${NODE_IMAGE} AS runtime

ENV NODE_ENV=production
ENV HOME=/cryptpad

RUN groupadd --gid 4001 cryptpad \
    && useradd --uid 4001 --gid 4001 --home-dir /cryptpad --create-home --shell /usr/sbin/nologin cryptpad

WORKDIR /cryptpad

COPY --from=build /etc/ssl/certs/ca-certificates.crt /etc/ssl/certs/ca-certificates.crt
COPY --from=build --chown=cryptpad:cryptpad /src /cryptpad
COPY --from=keycloak-helper /kc_client_init /kc_client_init
COPY --chown=cryptpad:cryptpad docker/cryptpad/docker-entrypoint.sh /usr/local/bin/cryptpad-entrypoint.sh
COPY --chown=cryptpad:cryptpad config/sso.js /cryptpad/config/sso.js
COPY --chown=cryptpad:cryptpad config/config.js config/infra.js /cryptpad/config/
COPY --chown=cryptpad:cryptpad customize /cryptpad/customize.local

RUN chmod 0755 /usr/local/bin/cryptpad-entrypoint.sh \
    && mkdir -p /cryptpad/blob /cryptpad/block /cryptpad/customize /cryptpad/data /cryptpad/datastore \
    && chown -R cryptpad:cryptpad /cryptpad

USER cryptpad

EXPOSE 3000

ENTRYPOINT ["/usr/local/bin/cryptpad-entrypoint.sh"]
CMD ["node", "server"]
