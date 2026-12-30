# ---------- builder ----------
FROM --platform=$BUILDPLATFORM oven/bun:1-alpine AS builder

WORKDIR /app

# Сначала копируем только файлы зависимостей для кэширования слоя
COPY package.json bun.lock ./
RUN bun install --frozen-lockfile

# Копируем исходники и собираем статику
COPY . .

ARG VITE_API_URL=/api
ENV VITE_API_URL=$VITE_API_URL

RUN bun run build

# ---------- runtime ----------
FROM nginx:alpine
COPY --from=builder /app/builder /usr/share/nginx/html

# Копируем свой конфиг nginx
COPY nginx.conf /etc/nginx/conf.d/default.conf

# Копируем собранную статику из adapter-static (папка build)
COPY --from=builder /app/build /usr/share/nginx/html

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]
