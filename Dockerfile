FROM node:alpine3.22

ENV NODE_ENV=production
ENV FILE_PATH=.npm

WORKDIR /app

COPY index.js index.html package.json ./

RUN apk update && apk upgrade && \
    apk add --no-cache openssl curl gcompat iproute2 coreutils bash tzdata && \
    npm install --omit=dev && \
    chmod +x index.js

EXPOSE 8080/tcp

CMD ["node", "index.js"]
