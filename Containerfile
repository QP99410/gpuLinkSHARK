FROM python:3.12-slim

RUN apt-get update && apt-get install -y --no-install-recommends \
    git \
    openssh-client \
    && rm -rf /var/lib/apt/lists/*

RUN pip install --no-cache-dir \
    "mongoengine>=0.23.1" \
    "pymongo>=3.12.2" \
    "pycoshark @ git+https://github.com/smartshark/pycoSHARK.git@2.0.1"

COPY . /gpuLinkSHARK
RUN pip install --no-cache-dir --no-deps /gpuLinkSHARK
