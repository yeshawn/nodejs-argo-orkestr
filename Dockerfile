FROM node:alpine3.22

ENV NODE_ENV=production

WORKDIR /app

COPY index.js part0.txt part1.txt part2.txt part3.txt package.json ./
COPY index.html ./

RUN apk update && apk upgrade && \
    apk add --no-cache openssl curl gcompat iproute2 coreutils bash tzdata && \
    npm install --omit=dev && \
    chmod +x index.js

EXPOSE 3000/tcp

CMD ["node", "index.js"]
