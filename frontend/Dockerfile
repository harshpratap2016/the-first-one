FROM node:18-bullseye-slim as build

WORKDIR /app

# Install build dependencies for native modules
RUN apt-get update && apt-get install -y --no-install-recommends \
	build-essential python3 && rm -rf /var/lib/apt/lists/*

# Install deps
COPY frontend/package.json frontend/package-lock.json* ./
RUN npm install

# Build
COPY frontend/ .
RUN npm run build

FROM nginx:alpine
COPY --from=build /app/dist /usr/share/nginx/html
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
