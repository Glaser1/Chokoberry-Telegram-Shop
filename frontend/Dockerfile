# syntax=docker/dockerfile:1

FROM node:22-alpine AS build

WORKDIR /app

COPY package*.json ./
RUN npm ci

COPY . .

ARG VITE_API_BASE_URL=/api
ARG VITE_PRODUCT_IMAGES_BASE_URL

ENV VITE_API_BASE_URL=$VITE_API_BASE_URL
ENV VITE_PRODUCT_IMAGES_BASE_URL=$VITE_PRODUCT_IMAGES_BASE_URL

RUN npm run build

FROM alpine:3.20 AS export

COPY --from=build /app/dist /app/dist

CMD ["sh", "-c", "rm -rf /frontend-dist/* && mkdir -p /frontend-dist && cp -r /app/dist/. /frontend-dist/"]
