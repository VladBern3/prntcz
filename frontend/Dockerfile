# Production-like frontend: static build served by nginx, which also proxies the API
# (same-origin, so session cookies just work).
FROM node:24-alpine AS build
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci --no-fund --no-audit
COPY . .
# Separate admin host (e.g. admin.prnt.cz); empty = admin under /admin on the shop host.
ARG VITE_ADMIN_HOST=
ENV VITE_ADMIN_HOST=$VITE_ADMIN_HOST
RUN npm run build

FROM nginx:1.29-alpine
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /app/dist /usr/share/nginx/html
EXPOSE 80
