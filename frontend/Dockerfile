# Multi-stage: build the Vite/React bundle, then serve it as static
# files via nginx -- no Node runtime in the final image.
FROM node:20-alpine AS build

WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci
COPY . .
# VITE_API_BASE_URL is baked in at build time (Vite inlines import.meta.env
# at build, not runtime) -- override via --build-arg if the backend isn't
# reachable at the default docker-compose service URL.
ARG VITE_API_BASE_URL=http://localhost:8000
ENV VITE_API_BASE_URL=$VITE_API_BASE_URL
RUN npm run build

FROM nginx:alpine
COPY --from=build /app/dist /usr/share/nginx/html
COPY nginx.conf /etc/nginx/conf.d/default.conf

EXPOSE 80
