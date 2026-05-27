# 🚀 MSA-Based Cross-Border E-Commerce AI Chatbot System
> **2026 Enterprise-Grade Production Infrastructure Package**

---

## 🌐 Language Navigation
* [English Version](#-english-version)
* [简体中文版本](#-简体中文版本)
* [한국어 버전](#-한국어-버전)
* [Quick Start (Universal)](#-quick-start--快速开始--빠른-시작)

---

## 🇺🇸 English Version

This repository contains a production-ready, full-stack AI chatbot infrastructure optimized for cross-border e-commerce. Built with Microservice Architecture (MSA), the system prioritizes enterprise security, container self-healing, and resource efficiency.

### ⚡ Core Technical Highlights
* **Nginx Edge Security Gate**: Full HTTPS/TLS (443) enforcement with automatic HTTP (80) redirection to prevent traffic hijacking.
* **Anti-DDoS Rate Limiting**: Built-in Leaky Bucket algorithm filtering brute-force traffic by restricting requests to 5r/s per IP, returning standard `429 Too Many Requests`.
* **Container Self-Healing**: Integrated Docker Healthcheck pipelines probing system vitals every 20s. Automates recovery and boot sequencing (`condition: service_healthy`).
* **Multi-Stage Build Optimization**: Discards heavy compilation dependencies post-build, shrinking the final backend runner image by over 60%.
* **Secure Environment Isolation**: Zero hardcoded credentials. All database configuration contexts are dynamically bound via `.env` matrix variables.

### 🛠️ Tech Stack
* **Frontend**: Vue 3, Vite, Nginx (Stable-Alpine)
* **Backend**: FastAPI, SQLAlchemy (Async), Uvicorn, Local RAG Engine
* **Database**: PostgreSQL 15 (Alpine)
* **AI Engine**: Ollama (Qwen2.5:1.5b LLM optimized for edge environments)

---

## 🇨🇳 简体中文版本

本项目是一个专为跨境电商设计的生产级全栈 AI 智能客服基础设施。系统全站采用微服务架构（MSA），具备高并发安全防护、故障自愈与极高资源优化率，非常适合云端分布式部署。

### ⚡ 核心技术亮点
* **Nginx 安全网关与强制加密**: 开启全站 HTTPS (443端口) 加密通信，配置 HTTP (80端口) 自动化 301 重定向，阻断流量劫持。
* **高并发防爬/防 DDoS 限流机制**: 内置限流算法（Rate Limiting），严格限制单一 IP 访问速率为 5r/s，将恶意攻击直接降级为 `429 Too Many Requests`。
* **容器自动化运维与故障自愈 (Self-Healing)**: 引入 Docker Healthcheck 健康检查机制，每 20 秒动态探测内部组件可用性，实现秒级故障自愈。
* **多阶段构建瘦身 (Multi-Stage Build)**: 彻底分离编译环境与运行环境，构建完成后完全销毁冗余工具链，使后端镜像最终体积**精简 60% 以上**。
* **环境隔离**: 拒绝任何代码层面的敏感信息硬编码，全站数据库密码、端口及 AI 路由均通过外部 `.env` 配置文件进行动态矩阵注入。

### 🛠️ 技术栈明细
* **前端 (Frontend)**: Vue 3, Vite, Nginx (Stable-Alpine)
* **后端 (Backend)**: FastAPI, SQLAlchemy (异步架构), Uvicorn, 本地 RAG 向量检索
* **数据库 (Database)**: PostgreSQL 15 (Alpine)
* **AI 引擎 (AI Engine)**: Ollama (Qwen2.5:1.5b 经过本地内存优化版本)

---

## 🇰🇷 한국어 버전

본 저장소는 크로스보더 이커머스 환경에 특화된 프로덕션 레벨의 풀스택 AI 챗봇 인프라 패키지입니다. 마이크로서비스 아키텍처(MSA)를 기반으로 설계되었으며, 엔터프라이즈급 보안 가벽, 컨테이너 자가 치유 시스템, 가상화 용량 최적화를 완벽하게 충족합니다.

### ⚡ 핵심 인프라 성과
* **Nginx 최앞단 보안 게이트웨이**: 80번 포트 진입 시 443번 보안 암호화 포트(HTTPS/TLS)로 즉시 강제 유도하는 자동 리다이렉트 체계 확립.
* **DDoS 방어 API Rate Limiting**: 동일 IP당 초당 요청 횟수를 5회(5r/s)로 제한하는 가벽 알고리즘을 최앞단에 탑재하여 무단 자원 도용을 `429 Too Many Requests` 코드로 차단.
* **도커 자가 치유 감시망 (Self-Healing)**: 20초 주기 내부 건강검진 API(`/api/health`) 연동 및 Docker Healthcheck 기능을 통한 장애 발생 시 자동 리부팅 구조화.
* **멀티 스테이지 경량화 빌드**: 빌드 스테이지와 런타임 스테이지를 완벽히 격리하여 패키지 컴파일 찌꺼기를 원천 제거, 최종 백엔드 도커 이미지 용량을 **60% 이상 슬림화**.
* **환경 변수(.env) 보안 격리**: 소스코드 내 하드코딩된 암호 및 접속 정보를 완전히 도려내어 외부 `.env` 장부 파일로 1급 기밀 격리 관리.

### 🛠️ 기술 스택
* **프론트엔드**: Vue 3, Vite, Nginx (Stable-Alpine)
* **백엔드**: FastAPI, SQLAlchemy (Async), Uvicorn, Local RAG 가속 엔진
* **데이터베이스**: PostgreSQL 15 (Alpine)
* **AI 엔진**: Ollama (Qwen2.5:1.5b 로컬 메모리 최적화 모델)

---

## 🚀 Quick Start / 快速开始 / 빠른 시작

### 1. Prepare AI Model (Host Machine)
```bash
ollama run qwen2.5:1.5b
```

### 2. One-Shot Environment Setup & Launch
```bash
cat << 'EOF' > .env
DB_USER=postgres
DB_PASSWORD=1234
DB_NAME=china_ai_db
DB_HOST=db
DB_PORT=5432
OLLAMA_HOST=localhost
BACKEND_INTERNAL_PORT=8000
EOF

docker-compose up --build -d
```