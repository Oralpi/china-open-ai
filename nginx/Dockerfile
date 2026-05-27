# Base image: Use official enterprise-grade lightweight stable Nginx Alpine image
# 베이스 이미지: 공식 엔터프라이즈급 경량화 버전인 Nginx Alpine 이미지를 기반으로 설정
FROM nginx:stable-alpine

# Delete default Nginx configuration file to prevent conflicts
# Nginx에 내장된 기본 환경 설정 파일을 삭제하여 설정 충돌을 미연에 방지
RUN rm /etc/nginx/conf.d/default.conf

# Copy our highly dense reverse proxy architecture file into Nginx configuration folder
# 위에서 작성한 고밀도 리버스 프록시 아키텍처 파일을 Nginx 설정 폴더 내부로 복사
COPY nginx.conf /etc/nginx/conf.d/

# Expose port 80 as the sole public gateway of our entire microservices infrastructure
# 전체 마이크로서비스 인프라의 유일한 공공 게이트웨이 통로로 80번 포트를 외부로 개방
EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]