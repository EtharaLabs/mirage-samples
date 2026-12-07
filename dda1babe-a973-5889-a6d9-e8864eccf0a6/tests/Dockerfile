# syntax=docker/dockerfile:1.12@sha256:93bfd3b68c109427185cd78b4779fc82b484b0b7618e36d0f104d4d801e66d25
# Separate verifier image. The toolkit is installed from a hash-locked manifest in a build stage
# that cross-installs wheels for the target platform; the runtime stage copies the result.
FROM --platform=$BUILDPLATFORM python:3.12-slim-trixie@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016 AS toolkit
ARG TARGETOS
ARG TARGETARCH
SHELL ["/bin/bash", "-o", "pipefail", "-c"]
COPY requirements.lock /build/requirements.lock
RUN case "${TARGETOS}/${TARGETARCH}" in \
      linux/amd64) machine=x86_64 ;; \
      linux/arm64) machine=aarch64 ;; \
      *) echo "unsupported platform ${TARGETOS}/${TARGETARCH}" >&2; exit 1 ;; \
    esac \
 && python3 -m pip install --no-cache-dir --disable-pip-version-check --require-hashes \
      --only-binary=:all: --python-version=3.12 --implementation=cp --abi=cp312 --abi=abi3 --abi=none \
      --platform="manylinux_2_28_${machine}" --platform="manylinux_2_17_${machine}" \
      --platform="manylinux2014_${machine}" --platform=any \
      --target=/opt/rewardkit --requirement=/build/requirements.lock

FROM python:3.12-slim-trixie@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016 AS verifier
LABEL org.opencontainers.image.source="https://github.com/EtharaLabs/mirage" \
      org.opencontainers.image.revision="harbor-rewardkit==0.2.4" \
      org.opencontainers.image.licenses="Apache-2.0" \
      org.opencontainers.image.base.name="docker.io/library/python:3.12-slim-trixie" \
      org.opencontainers.image.base.digest="sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016"
SHELL ["/bin/bash", "-o", "pipefail", "-c"]
COPY --from=toolkit /opt/rewardkit /opt/rewardkit
ENV PYTHONPATH=/opt/rewardkit \
    PATH=/opt/rewardkit/bin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin
RUN apt-get update -q \
 && apt-get install -q -y --no-install-recommends libssl3t64=3.5.10-1~deb13u1 openssl=3.5.10-1~deb13u1 openssl-provider-legacy=3.5.10-1~deb13u1 libzstd1=1.5.7+dfsg-1+deb13u1 \
 && rm -rf /var/lib/apt/lists/* \
 && groupadd --gid 1001 verifier \
 && useradd --uid 1001 --gid 1001 --no-create-home --shell /bin/bash verifier \
 && mkdir -p /logs/verifier /logs/artifacts /workspace /app /tests \
 && chown -R 1001:1001 /logs /workspace /app \
 && python3 -c "import rewardkit"
COPY test.sh /tests/test.sh
COPY test_output.py cheat.py sites.json reward.toml cheat-checks.json /tests/
COPY .veto/veto.toml /tests/.veto/veto.toml
COPY .ctrf/ctrf.py /tests/.ctrf/ctrf.py
WORKDIR /tests
USER 1001:1001
CMD ["/bin/bash", "/tests/test.sh"]
