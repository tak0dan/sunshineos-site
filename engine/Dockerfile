FROM node:24-alpine
WORKDIR /app
COPY engine/server.mjs ./server.mjs
COPY index.html release.json editions.json .nojekyll ./
COPY assets/ ./assets/
COPY download/ ./download/
COPY editions/ ./editions/
COPY releases/ ./releases/
COPY suns/ ./suns/
COPY uk/ ./uk/
ENV NODE_ENV=production PORT=8080 SITE_ROOT=/app
EXPOSE 8080
USER node
CMD ["node", "server.mjs"]
