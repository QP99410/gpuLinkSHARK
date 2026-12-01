FROM smartshark/base:latest

RUN apt-get update && apt-get install -y --no-install-recommends openssh-client \
    && rm -rf /var/lib/apt/lists/*

COPY gpuLinkSHARK_fork /gpuLinkSHARK
RUN pip3 install --no-cache-dir --no-deps /gpuLinkSHARK
