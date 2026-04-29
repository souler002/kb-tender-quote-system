# 六更石智能知识库+应标报价系统 - 开发计划

## 文档信息

| 属性 | 内容 |
|------|------|
| 项目名称 | 六更石智能知识库+应标报价系统 |
| 文档类型 | 开发计划 |
| 版本 | v1.0 |
| 创建日期 | 2026-04-29 |

---

## 1. 项目概述

### 1.1 项目定位

本项目旨在为六更石安全科技构建一套AI Agent驱动的「智能知识库+应标报价系统」，通过智能化手段提升招投标工作效率，实现知识资产的集中管控与复用。

### 1.2 项目范围

**包含范围：**
- 知识库管理模块（产品资料、报价、标书、资质）
- 标书智能解析模块（文件解析、结构化输出、相似案例推荐）
- 应标内容生成模块（技术方案、商务方案、文档导出）
- 智能报价模块（AI对话式报价、产品检索、多版本报价）
- 工作流与协作模块（任务管理、在线评审、消息通知）
- 系统管理模块（用户权限、操作日志、数据看板）

**不包含范围：**
- 移动端App开发
- ERP/CRM系统对接（一期）
- 自研大模型训练

---

## 2. 技术架构设计

### 2.1 系统架构图

```
┌─────────────────────────────────────────────────────────────────────────┐
│                           前端层 (Frontend)                            │
│  React + TypeScript + Ant Design Pro + React Query + Zustand          │
└─────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                           API网关层 (Gateway)                           │
│  Kong / Nginx (负载均衡、限流、认证)                                      │
└─────────────────────────────────────────────────────────────────────────┘
                                    │
                    ┌───────────────┼───────────────┐
                    ▼               ▼               ▼
         ┌──────────────────┐ ┌──────────────┐ ┌──────────────┐
         │   用户API服务    │ │  文档处理服务 │ │   AI Agent   │
         │   (User API)     │ │  (Document)  │ │   服务       │
         └──────────────────┘ └──────────────┘ └──────────────┘
                    │               │               │
                    └───────────────┼───────────────┘
                                    ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                          数据服务层 (Data Layer)                        │
│                                                                         │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐ │
│  │ PostgreSQL  │  │   Redis     │  │   Milvus    │  │   MinIO     │ │
│  │ (主数据库)   │  │  (缓存/会话) │  │ (向量检索)  │  │ (文件存储)  │ │
│  └─────────────┘  └─────────────┘  └─────────────┘  └─────────────┘ │
└─────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                          AI能力层 (AI Layer)                            │
│                                                                         │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐ │
│  │  标书解析    │  │  应标生成    │  │  智能报价    │  │  向量化检索  │ │
│  │   Agent     │  │   Agent      │  │   Agent     │  │   Engine    │ │
│  └─────────────┘  └─────────────┘  └─────────────┘  └─────────────┘ │
│                                                                         │
│  底层模型: OpenAI GPT-4 / 通义千问 / 智谱GLM                            │
└─────────────────────────────────────────────────────────────────────────┘
```

### 2.2 技术栈选型

#### 前端技术栈

| 类别 | 技术选型 | 版本 | 说明 |
|------|----------|------|------|
| 框架 | React | 18.x | 函数式组件 + Hooks |
| 语言 | TypeScript | 5.x | 类型安全 |
| UI库 | Ant Design Pro | 5.x | 企业级组件库 |
| 状态管理 | Zustand | 4.x | 轻量级状态管理 |
| HTTP客户端 | Axios | 1.x | API请求封装 |
| 富文本编辑器 | TipTap | 2.x | 文档编辑 |
| 文档预览 | docx-preview / pdfjs | latest | Word/PDF预览 |
| 构建工具 | Vite | 5.x | 快速构建 |

#### 后端技术栈

| 类别 | 技术选型 | 版本 | 说明 |
|------|----------|------|------|
| 框架 | FastAPI | 0.108.x | Python异步框架 |
| ORM | SQLAlchemy | 2.x | 数据库ORM |
| 数据库 | PostgreSQL | 15.x | 主数据库 |
| 缓存 | Redis | 7.x | 缓存+会话 |
| 向量数据库 | Milvus | 2.3.x | 向量检索 |
| 文件存储 | MinIO | latest | 对象存储 |
| 任务队列 | Celery | 5.x | 异步任务 |
| 文档处理 | PyMuPDF / python-docx | latest | PDF/Word解析 |
| AI SDK | LangChain | 0.1.x | AI能力封装 |

#### 基础设施

| 类别 | 技术选型 | 说明 |
|------|----------|------|
| 容器化 | Docker + Docker Compose | 服务容器化 |
| 反向代理 | Nginx | 负载均衡/HTTPS |
| 日志 | ELK Stack / Loki | 日志收集与分析 |
| 监控 | Prometheus + Grafana | 系统监控 |
| CI/CD | GitHub Actions / GitLab CI | 持续集成部署 |

### 2.3 数据库设计

#### 核心表结构

```sql
-- 用户与权限
CREATE TABLE users (
    id UUID PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    email VARCHAR(100),
    role VARCHAR(20) NOT NULL, -- admin, manager, engineer, viewer
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- 产品库
CREATE TABLE products (
    id UUID PRIMARY KEY,
    name VARCHAR(200) NOT NULL,
    model VARCHAR(100),
    category VARCHAR(50),
    specs JSONB, -- 规格参数
    scenario VARCHAR(100), -- 适用场景
    vendor VARCHAR(100),
    embedding_id VARCHAR(100), -- 向量ID
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- 产品报价
CREATE TABLE product_prices (
    id UUID PRIMARY KEY,
    product_id UUID REFERENCES products(id),
    price_type VARCHAR(20), -- standard, discount, custom
    unit_price DECIMAL(12, 2),
    valid_from DATE,
    valid_to DATE,
    customer_level VARCHAR(20),
    created_at TIMESTAMP DEFAULT NOW()
);

-- 历史标书
CREATE TABLE historical_tenders (
    id UUID PRIMARY KEY,
    title VARCHAR(300),
    industry VARCHAR(50),
    project_type VARCHAR(50),
    amount_range VARCHAR(50),
    status VARCHAR(20), -- won, lost, pending
    file_path VARCHAR(500),
    tags JSONB,
    embedding_id VARCHAR(100),
    created_at TIMESTAMP DEFAULT NOW()
);

-- 企业资质
CREATE TABLE credentials (
    id UUID PRIMARY KEY,
    name VARCHAR(200) NOT NULL,
    type VARCHAR(50), -- certificate, license, award
    file_path VARCHAR(500),
    valid_from DATE,
    valid_to DATE,
    created_at TIMESTAMP DEFAULT NOW()
);

-- 报价单
CREATE TABLE quotations (
    id UUID PRIMARY KEY,
    project_name VARCHAR(300),
    customer_name VARCHAR(200),
    version VARCHAR(20), -- basic, standard, premium
    total_amount DECIMAL(12, 2),
    status VARCHAR(20), -- draft, reviewed, submitted
    created_by UUID REFERENCES users(id),
    created_at TIMESTAMP DEFAULT NOW()
);

-- 报价明细
CREATE TABLE quotation_items (
    id UUID PRIMARY KEY,
    quotation_id UUID REFERENCES quotations(id),
    product_id UUID REFERENCES products(id),
    quantity INT,
    unit_price DECIMAL(12, 2),
    discount DECIMAL(5, 2),
    subtotal DECIMAL(12, 2),
    remark TEXT
);

-- 应标任务
CREATE TABLE tender_tasks (
    id UUID PRIMARY KEY,
    tender_name VARCHAR(300),
    file_path VARCHAR(500),
    status VARCHAR(20), -- pending, processing, reviewing, completed
    assigned_to UUID REFERENCES users(id),
    deadline DATE,
    created_at TIMESTAMP DEFAULT NOW()
);

-- 标书解析结果
CREATE TABLE tender_analysis (
    id UUID PRIMARY KEY,
    task_id UUID REFERENCES tender_tasks(id),
    project_overview TEXT,
    technical_requirements JSONB,
    business_requirements JSONB,
    credential_requirements JSONB,
    score_criteria JSONB,
    deadline DATE,
    created_at TIMESTAMP DEFAULT NOW()
);

-- 操作日志
CREATE TABLE operation_logs (
    id UUID PRIMARY KEY,
    user_id UUID REFERENCES users(id),
    action VARCHAR(50),
    resource_type VARCHAR(50),
    resource_id UUID,
    details JSONB,
    ip_address VARCHAR(50),
    created_at TIMESTAMP DEFAULT NOW()
);
```

---

## 3. 开发阶段规划

### 3.1 阶段一：需求确认与设计 (P1) - 2周

#### 目标
完成需求文档评审确认，输出技术方案设计。

#### 主要任务

| 任务 | 描述 | 预计工时 |
|------|------|----------|
| T1.1 | 需求评审会议，确认功能优先级 | 8h |
| T1.2 | UI原型设计与评审 | 16h |
| T1.3 | 数据库详细设计 | 16h |
| T1.4 | API接口设计 (OpenAPI规范) | 16h |
| T1.5 | AI Agent架构设计 | 16h |
| T1.6 | 安全与权限设计 | 8h |
| T1.7 | 基础设施环境规划 | 8h |

#### 交付物
- [ ] 确认后的需求文档
- [ ] UI原型图 (Figma/Sketch)
- [ ] 数据库ER图
- [ ] API接口文档
- [ ] 技术架构设计文档
- [ ] 安全设计文档

#### 里程碑
**P1 结束里程碑**: 技术方案签署完成，进入开发阶段

---

### 3.2 阶段二：基础架构搭建 (P2) - 3周

#### 目标
完成系统基础架构搭建，知识库底座建设。

#### 主要任务

| 任务 | 描述 | 预计工时 |
|------|------|----------|
| T2.1 | 项目初始化 (前后端脚手架) | 8h |
| T2.2 | CI/CD流水线配置 | 16h |
| T2.3 | 数据库环境搭建 | 8h |
| T2.4 | 向量数据库部署 | 8h |
| T2.5 | 文件存储服务配置 | 8h |
| T2.6 | 用户认证模块开发 | 24h |
| T2.7 | RBAC权限模块开发 | 24h |
| T2.8 | 基础前端框架搭建 | 16h |
| T2.9 | 产品资料入库功能开发 | 32h |
| T2.10 | 产品报价维护功能开发 | 24h |
| T2.11 | 基础检索功能开发 | 24h |

#### 交付物
- [ ] 可运行的基础系统
- [ ] 用户认证与权限模块
- [ ] 产品资料管理基础功能
- [ ] 产品报价管理基础功能

#### 里程碑
**P2 结束里程碑**: 知识库底座上线，具备基础数据管理能力

---

### 3.3 阶段三：核心功能开发 (P3) - 4周

#### 目标
完成标书解析、应标生成、智能报价三大核心模块开发。

#### 3.3.1 标书智能解析模块

| 任务 | 描述 | 预计工时 |
|------|------|----------|
| T3.1.1 | PDF解析服务开发 | 32h |
| T3.1.2 | Word解析服务开发 | 24h |
| T3.1.3 | 标书内容结构化提取 | 40h |
| T3.1.4 | 解析结果前端展示与编辑 | 16h |
| T3.1.5 | 资质合规性检查 | 16h |
| T3.1.6 | 相似案例推荐 | 24h |

#### 3.3.2 应标内容生成模块

| 任务 | 描述 | 预计工时 |
|------|------|----------|
| T3.2.1 | 技术方案生成Agent | 40h |
| T3.2.2 | 商务方案生成Agent | 32h |
| T3.2.3 | 技术偏差表生成 | 24h |
| T3.2.4 | 富文本编辑器集成 | 24h |
| T3.2.5 | 版本对比功能 | 16h |
| T3.2.6 | Word导出功能 | 24h |
| T3.2.7 | PDF导出功能 | 24h |

#### 3.3.3 智能报价模块

| 任务 | 描述 | 预计工时 |
|------|------|----------|
| T3.3.1 | 报价对话Agent | 40h |
| T3.3.2 | 产品检索增强 | 16h |
| T3.3.3 | 报价单编辑功能 | 24h |
| T3.3.4 | 多版本报价 | 16h |
| T3.3.5 | 报价单导出 (Excel/PDF) | 24h |
| T3.3.6 | 历史报价查询 | 16h |

#### 3.3.4 知识库增强

| 任务 | 描述 | 预计工时 |
|------|------|----------|
| T3.4.1 | 历史标书入库 | 24h |
| T3.4.2 | 企业资质库 | 16h |
| T3.4.3 | 知识更新通知 | 16h |

#### 交付物
- [ ] 标书智能解析模块
- [ ] 应标内容生成模块
- [ ] 智能报价模块
- [ ] 知识库增强功能

#### 里程碑
**P3 结束里程碑**: 核心功能开发完成，进入测试阶段

---

### 3.4 阶段四：集成测试与优化 (P4) - 2周

#### 目标
完成系统集成测试，问题修复，性能优化。

#### 主要任务

| 任务 | 描述 | 预计工时 |
|------|------|----------|
| T4.1 | 功能测试 | 40h |
| T4.2 | 集成测试 | 32h |
| T4.3 | 性能测试 | 24h |
| T4.4 | 安全测试 | 16h |
| T4.5 | 问题修复 | 32h |
| T4.6 | 性能优化 | 24h |
| T4.7 | 用户UAT测试 | 24h |
| T4.8 | 操作培训 | 16h |

#### 交付物
- [ ] 测试报告
- [ ] 问题修复记录
- [ ] 性能测试报告
- [ ] 安全测试报告
- [ ] 操作培训视频

#### 里程碑
**P4 结束里程碑**: 系统测试通过，具备上线条件

---

### 3.5 阶段五：正式上线 (P5) - 1周

#### 目标
完成生产环境部署，系统正式投入使用。

#### 主要任务

| 任务 | 描述 | 预计工时 |
|------|------|----------|
| T5.1 | 生产环境部署 | 16h |
| T5.2 | 数据迁移 | 16h |
| T5.3 | 上线验证 | 8h |
| T5.4 | 培训与文档交付 | 16h |
| T5.5 | 验收签字 | 8h |

#### 交付物
- [ ] 部署文档
- [ ] 用户使用手册
- [ ] API接口文档
- [ ] 验收报告

#### 里程碑
**P5 结束里程碑**: 系统正式上线，运行稳定

---

## 4. 开发团队配置

### 4.1 角色与职责

| 角色 | 人数 | 主要职责 |
|------|------|----------|
| 项目经理 | 1 | 项目整体管理、进度把控、客户沟通 |
| 技术负责人 | 1 | 技术架构设计、代码评审、难点攻关 |
| 后端开发 | 2-3 | API开发、AI Agent开发、数据库开发 |
| 前端开发 | 2 | UI开发、功能实现、用户体验 |
| AI工程师 | 1 | LLM集成、Prompt优化、向量检索 |
| 测试工程师 | 1 | 测试用例设计、功能测试、性能测试 |
| 运维工程师 | 1 (兼职) | 环境部署、监控维护、日志分析 |

### 4.2 开发工具配置

| 工具类别 | 选型 |
|----------|------|
| 项目管理 | Jira / Teambition |
| 代码管理 | GitLab / GitHub |
| 文档协作 | 语雀 / Notion |
| 原型设计 | Figma |
| 接口调试 | Postman / Apifox |
| 监控 | Prometheus + Grafana |
| 日志 | ELK / Loki |

---

## 5. 风险评估与应对

### 5.1 技术风险

| 风险项 | 影响程度 | 应对措施 |
|--------|----------|----------|
| AI解析准确率不足 | 高 | 增加人工校正环节，持续优化Prompt |
| 向量检索效果不理想 | 中 | 调整向量模型，优化检索策略 |
| 大模型调用成本超预期 | 中 | 实施缓存策略，优化调用频率 |
| 文档解析格式兼容性问题 | 中 | 增加格式转换层，多种解析方案兜底 |

### 5.2 项目风险

| 风险项 | 影响程度 | 应对措施 |
|--------|----------|----------|
| 需求变更频繁 | 中 | 严格变更流程，保留历史版本 |
| 客户数据准备延迟 | 高 | 提前沟通，制定数据模板 |
| 验收标准不明确 | 中 | 早期确认验收标准，书面记录 |
| 人员变动 | 中 | 代码文档化，关键岗位backup |

---

## 6. 质量保障

### 6.1 代码质量

- 代码规范: ESLint + Prettier (前端) / Black + Ruff (Python)
- 单元测试覆盖率: ≥80%
- Code Review: 所有MR必须经过至少1人评审
- 静态分析: SonarQube

### 6.2 测试策略

| 测试类型 | 覆盖范围 | 阶段 |
|----------|----------|------|
| 单元测试 | 核心业务逻辑 | 持续 |
| 集成测试 | 模块间接口 | 开发完成后 |
| 功能测试 | 全部功能 | P4阶段 |
| 性能测试 | 关键接口 | P4阶段 |
| 安全测试 | 认证、权限、数据 | P4阶段 |
| UAT | 业务流程 | P4阶段 |

### 6.3 发布标准

- [ ] 所有P0/P1级bug已修复
- [ ] 测试覆盖率达标
- [ ] 代码审查通过
- [ ] 安全扫描无高危漏洞
- [ ] 性能指标达标
- [ ] 文档完整

---

## 7. 里程碑汇总

| 阶段 | 里程碑 | 完成时间 | 周期 |
|------|--------|----------|------|
| P1 | 需求确认与设计完成 | 第2周周末 | 2周 |
| P2 | 知识库底座上线 | 第5周周末 | 3周 |
| P3 | 核心功能开发完成 | 第9周周末 | 4周 |
| P4 | 测试通过，具备上线条件 | 第11周周末 | 2周 |
| P5 | 正式上线 | 第12周周末 | 1周 |

**总工期: 12周**

---

## 8. 后续迭代建议

### 一期上线后建议迭代方向

1. **移动端支持** - 开发小程序/移动App
2. **ERP/CRM对接** - 与企业现有系统集成
3. **智能问答** - 知识库智能问答机器人
4. **数据分析** - 业务数据分析与报表
5. **多语言支持** - 扩展海外市场

---

*本开发计划基于项目规格说明书创建，将根据实际执行情况动态调整。*