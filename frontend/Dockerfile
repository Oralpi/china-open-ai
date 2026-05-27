# ==================================================
# Build Vue source code in Node.js environment
# Node.js 환경에서 Vue 소스코드 빌드 수행
# ==================================================
FROM node:24-alpine AS build-stage

# Set working directory / 컨테이너 내 프론트엔드 작업 디렉토리 설정
WORKDIR /app

# Copy package files first for caching / 캐시 효율을 위해 패키지 파일만 먼저 복사
COPY package*.json ./

# Clean install dependencies / 의존성 패키지 클린 설치
RUN npm install

# Copy all remaining source codes / 나머지 모든 소스코드 복사
COPY . .

# Execute production build / Vue 정적 파일 압축 빌드 실행 (dist 폴더 생성)
RUN npm run build

# ==================================================
# Serve built static files using Nginx web server
# 빌드된 정적 파일을 Nginx 웹서버에 탑재하여 배포
# ==================================================
FROM nginx:stable-alpine AS production-stage

# Completely wipe out default Nginx landing pages to prevent the 'Welcome Trap'
# Nginx 베이스 이미지에 내장된 기본 웰컴 파일들을 완벽하게 박멸하여 캐시 트랩을 차단
RUN rm -rf /usr/share/nginx/html/*

# Copy built static assets from build-stage to Nginx public directory
# 빌드 스테이지에서 생선된 순수 HTML/JS 결과물만 Nginx 기본 웹서버 경로로 복사
COPY --from=build-stage /app/dist /usr/share/nginx/html

# Copy custom Nginx configuration / Nginx 전용 환경 설정 파일 복사
COPY nginx.conf /etc/nginx/conf.d/default.conf

# Expose port 80 / 웹서버 기본 포트인 80번 개방
EXPOSE 80

# Start Nginx server in foreground / 백그라운드 구동을 위해 Nginx 데몬 실행
CMD ["nginx", "-g", "daemon off;"]