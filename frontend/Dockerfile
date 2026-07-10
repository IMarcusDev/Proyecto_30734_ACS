FROM node:24-alpine AS build

WORKDIR /app

COPY package.json package-lock.json nuxt.config.ts ./
RUN npm ci --no-audit --no-fund

COPY app.vue ./
COPY assets ./assets
COPY components ./components
COPY composables ./composables
COPY layouts ./layouts
COPY middleware ./middleware
COPY pages ./pages

RUN npm run build

FROM node:24-alpine

WORKDIR /app
ENV NODE_ENV=production

COPY --from=build /app/.output ./.output

USER node

EXPOSE 3000

CMD ["node", ".output/server/index.mjs"]
