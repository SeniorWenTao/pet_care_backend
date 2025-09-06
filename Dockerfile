FROM ubuntu:latest
LABEL authors="weiwentao"

ENTRYPOINT ["top", "-b"]