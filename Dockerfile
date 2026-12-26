FROM node:24-bookworm-slim AS node
FROM python:3.12-slim-bookworm AS toolchain
COPY --from=node /usr/local/bin/node /usr/local/bin/node
RUN apt-get update && apt-get install -y --no-install-recommends g++ make \
    && rm -rf /var/lib/apt/lists/* && node --version && g++ --version
ENV PYTHONDONTWRITEBYTECODE=1
# Local audit image
FROM toolchain AS audit
RUN useradd --create-home reviewer
WORKDIR /work
COPY --chown=reviewer:reviewer . .
RUN install -d -o reviewer -g reviewer /work/out /work/build
USER reviewer
CMD ["make", "check"]
