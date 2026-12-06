# syntax=docker/dockerfile:1.12@sha256:93bfd3b68c109427185cd78b4779fc82b484b0b7618e36d0f104d4d801e66d25
# The repository the agent reads, at the sole parent of the fix commits. The checkout is fetched
# and sanitized on the build platform, then given one root commit with a fixed synthetic identity
# so the delivered tree carries no upstream history; the runtime stage copies it in one layer.
FROM --platform=$BUILDPLATFORM python:3.12-slim-bookworm@sha256:44cf1793efa7c7a476bb0f2cff81443f4a072c90c1cb127e2924933daa3e8c64 AS checkout
ARG TARGETOS
ARG TARGETARCH
SHELL ["/bin/bash", "-o", "pipefail", "-c"]
COPY sanitize.py /opt/hg/sanitize.py
RUN apt-get update -q \
 && apt-get install -q -y --no-install-recommends ca-certificates=20250419~deb12u2 git=1:2.39.5-0+deb12u3 \
 && rm -rf /var/lib/apt/lists/*
WORKDIR /src/pandas-dev__pandas
RUN git init -q . \
 && git fetch -q --depth 1 https://github.com/pandas-dev/pandas.git 03e5d938adbd3ec9314c326b002170b73bde2c9f \
 && git checkout -q FETCH_HEAD \
 && python3 /opt/hg/sanitize.py /src/pandas-dev__pandas --languages python --strip-tests \
 && rm -rf .git \
 && git init -q -b base . \
 && git add -A \
 && GIT_AUTHOR_DATE="1792201330 +0000" GIT_COMMITTER_DATE="1792201330 +0000" \
    git -c user.name=checkout -c user.email=checkout@mirage.invalid commit -q -m base \
 && rm -f .git/COMMIT_EDITMSG .git/description \
 && rm -rf .git/hooks .git/logs .git/info .git/branches

FROM python:3.12-slim-bookworm@sha256:44cf1793efa7c7a476bb0f2cff81443f4a072c90c1cb127e2924933daa3e8c64 AS runtime
LABEL org.opencontainers.image.source="https://github.com/pandas-dev/pandas.git" \
      org.opencontainers.image.revision="03e5d938adbd3ec9314c326b002170b73bde2c9f" \
      org.opencontainers.image.licenses="BSD-3-Clause" \
      org.opencontainers.image.base.name="docker.io/library/python:3.12-slim-bookworm" \
      org.opencontainers.image.base.digest="sha256:44cf1793efa7c7a476bb0f2cff81443f4a072c90c1cb127e2924933daa3e8c64"
SHELL ["/bin/bash", "-o", "pipefail", "-c"]
RUN apt-get update -q \
 && apt-get install -q -y --no-install-recommends git=1:2.39.5-0+deb12u3 \
 && rm -rf /var/lib/apt/lists/* \
 && groupadd --gid 1000 agent \
 && useradd --uid 1000 --gid 1000 --create-home --home-dir /home/agent --shell /bin/bash agent \
 && mkdir -p /logs/agent /logs/verifier /logs/artifacts /workspace \
 && chown 1000:1000 /workspace \
 && git config --system --add safe.directory '*'
COPY --from=checkout --chown=1000:1000 /src/pandas-dev__pandas /workspace/pandas-dev__pandas
WORKDIR /workspace
USER 1000:1000
CMD ["/bin/bash"]
