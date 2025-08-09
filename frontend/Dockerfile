# build stage
FROM node:20-alpine AS build
WORKDIR /app
COPY frontend/package.json frontend/package-lock.json* /app/
RUN npm install --no-audit --no-fund
COPY frontend /app
RUN npm run build

# serve stage
FROM nginx:alpine
COPY --from=build /app/dist /usr/share/nginx/html
COPY frontend/public/manifest.webmanifest /usr/share/nginx/html/manifest.webmanifest
COPY frontend/public/service-worker.js /usr/share/nginx/html/service-worker.js

# Basic SPA routing
RUN rm /etc/nginx/conf.d/default.conf
COPY frontend/nginx.conf /etc/nginx/conf.d/default.conf
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]