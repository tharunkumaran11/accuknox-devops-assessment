FROM ubuntu:22.04

RUN apt-get update && apt-get install -y cowsay fortune-mod fortunes-min netcat-openbsd

ENV PATH="/usr/games:${PATH}"

WORKDIR /app

COPY wisecow.sh .

EXPOSE 4499

CMD ["bash", "wisecow.sh"]


