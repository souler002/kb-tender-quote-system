# 六更石智能知识库+应标报价系统 - 数据库设计文档

## 文档信息

| 属性 | 内容 |
|------|------|
| 项目名称 | 六更石智能知识库+应标报价系统 |
| 文档类型 | 数据库设计 |
| 版本 | v1.0 |

---

## 1. 设计原则

### 1.1 总体原则

本系统数据库设计遵循以下核心原则，以确保系统的可靠性、可扩展性和可维护性：

**范式与反范式平衡**：在满足第三范式的基础上，针对高频查询场景适当引入冗余，以提升查询性能。核心业务表遵循严格范式，避免数据冗余导致的更新异常；对于日志、统计等辅助表，可适当采用反范式设计。

**命名规范统一**：所有表名、字段名均采用小写字母加下划线的命名方式（snake_case），确保跨平台一致性。表名使用名词单数形式，字段名准确反映其业务含义。

**可扩展性优先**：核心表设计预留扩展字段（extend_fields JSONB类型），支持未来业务变更而无需频繁修改表结构。枚举类字段采用字符串类型而非整型，便于后期扩展新类型。

### 1.2 安全设计

**敏感数据保护**：用户密码采用bcrypt加密存储，密码字段永不明文返回。报价、薪资等敏感字段在应用层加密后存储，加密密钥由专门的密钥管理服务管理。

**隐私合规**：个人身份信息（身份证号、手机号等）采用脱敏处理后存储，仅管理员可见完整信息。操作日志完整记录数据变更前后值，满足审计需求。

---

## 2. 数据库选型

### 2.1 存储方案

| 数据库类型 | 用途 | 说明 |
|------------|------|------|
| PostgreSQL 15+ | 主数据库 | 存储结构化业务数据，支持复杂查询和事务 |
| Redis 7+ | 缓存层 | 热点数据缓存、会话存储、限流计数 |
| Milvus 2.3+ | 向量数据库 | 语义检索、相似度匹配 |
| MinIO | 对象存储 | 文档、图片等非结构化数据存储 |

### 2.2 字符集与排序规则

所有数据库统一使用UTF-8字符集，确保中文字符正确存储。排序规则采用zh_CN.utf8，支持中文拼音排序。

---

## 3. 核心数据表设计

### 3.1 用户与权限体系

#### 3.1.1 用户表（users）

```sql
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    username VARCHAR(50) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    email VARCHAR(100),
    phone VARCHAR(20),
    real_name VARCHAR(50),
    avatar VARCHAR(500),
    role VARCHAR(20) NOT NULL DEFAULT 'engineer' CHECK (role IN ('admin', 'manager', 'engineer', 'viewer')),
    status VARCHAR(20) NOT NULL DEFAULT 'active' CHECK (status IN ('active', 'inactive', 'banned')),
    last_login_at TIMESTAMP,
    last_login_ip VARCHAR(50),
    created_by UUID REFERENCES users(id),
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    deleted_at TIMESTAMP
);

CREATE INDEX idx_users_username ON users(username);
CREATE INDEX idx_users_role ON users(role);
CREATE INDEX idx_users_status ON users(status);
CREATE INDEX idx_users_created_at ON users(created_at);
```

**设计说明**：用户表采用软删除机制，通过deleted_at字段标记删除记录，便于数据恢复和审计追踪。role字段限制为四个预定义角色，权限控制粒度到角色级别。

#### 3.1.2 角色表（roles）

```sql
CREATE TABLE roles (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(50) NOT NULL UNIQUE,
    description VARCHAR(200),
    is_system BOOLEAN NOT NULL DEFAULT FALSE,
    permissions JSONB NOT NULL DEFAULT '[]',
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- 预置角色数据
INSERT INTO roles (name, description, is_system, permissions) VALUES
('admin', '超级管理员', TRUE, '["all"]'),
('manager', '知识库管理员', TRUE, '["knowledge:*", "tender:*", "quotation:*"]'),
('engineer', '售前工程师', TRUE, '["tender:read", "tender:write", "quotation:*", "knowledge:read"]'),
('viewer', '只读用户', TRUE, '["tender:read", "quotation:read", "knowledge:read"]');
```

#### 3.1.3 操作日志表（operation_logs）

```sql
CREATE TABLE operation_logs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id),
    action VARCHAR(50) NOT NULL,
    resource_type VARCHAR(50) NOT NULL,
    resource_id UUID,
    old_value JSONB,
    new_value JSONB,
    ip_address VARCHAR(50),
    user_agent VARCHAR(500),
    request_method VARCHAR(10),
    request_path VARCHAR(200),
    request_params JSONB,
    response_status INT,
    error_message TEXT,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_logs_user_id ON operation_logs(user_id);
CREATE INDEX idx_logs_action ON operation_logs(action);
CREATE INDEX idx_logs_resource ON operation_logs(resource_type, resource_id);
CREATE INDEX idx_logs_created_at ON operation_logs(created_at);
```

**设计说明**：操作日志完整记录数据变更前后状态，支持事后审计和问题排查。保留请求上下文信息（IP、UA、请求路径），便于安全分析。

---

### 3.2 知识库模块

#### 3.2.1 产品表（products）

```sql
CREATE TABLE products (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(200) NOT NULL,
    model VARCHAR(100),
    category VARCHAR(50),
    sub_category VARCHAR(50),
    brand VARCHAR(100),
    vendor VARCHAR(100),
    specs JSONB,
    description TEXT,
    scenario VARCHAR(200),
    features TEXT[],
    certification VARCHAR(200),
    status VARCHAR(20) NOT NULL DEFAULT 'active' CHECK (status IN ('active', 'inactive', 'deprecated')),
    embedding_id VARCHAR(100),
    tags VARCHAR(200)[],
    extend_fields JSONB,
    created_by UUID REFERENCES users(id),
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    deleted_at TIMESTAMP
);

CREATE INDEX idx_products_name ON products(name);
CREATE INDEX idx_products_category ON products(category);
CREATE INDEX idx_products_model ON products(model);
CREATE INDEX idx_products_status ON products(status);
CREATE INDEX idx_products_created_at ON products(created_at);
```

**设计说明**：产品表采用JSONB存储规格参数，支持不同类别产品的差异化规格字段。tags字段支持多标签，便于多维度检索。embedding_id关联向量数据库，实现语义检索。

#### 3.2.2 产品报价表（product_prices）

```sql
CREATE TABLE product_prices (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    product_id UUID NOT NULL REFERENCES products(id),
    price_type VARCHAR(20) NOT NULL CHECK (price_type IN ('standard', 'discount', 'custom', 'cost')),
    unit_price DECIMAL(12, 2) NOT NULL,
    currency VARCHAR(10) NOT NULL DEFAULT 'CNY',
    unit VARCHAR(20) DEFAULT '套',
    discount_rate DECIMAL(5, 4),
    valid_from DATE NOT NULL,
    valid_to DATE,
    customer_level VARCHAR(20),
    region VARCHAR(50),
    project_type VARCHAR(50),
    min_quantity INT DEFAULT 1,
    max_quantity INT,
    price_source VARCHAR(50),
    notes TEXT,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_by UUID REFERENCES users(id),
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    deleted_at TIMESTAMP
);

CREATE INDEX idx_prices_product ON product_prices(product_id);
CREATE INDEX idx_prices_validity ON product_prices(valid_from, valid_to);
CREATE INDEX idx_prices_type ON product_prices(price_type);
CREATE INDEX idx_prices_active ON product_prices(is_active);
```

**设计说明**：报价表支持多价格类型（标准价、折扣价、定制价、成本价），按客户等级、区域、项目类型差异化定价。valid_from和valid_to定义价格有效期，过期价格自动失效。

#### 3.2.3 历史标书表（historical_tenders）

```sql
CREATE TABLE historical_tenders (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    title VARCHAR(300) NOT NULL,
    tender_no VARCHAR(100),
    industry VARCHAR(50),
    project_type VARCHAR(50),
    amount_range VARCHAR(50),
    amount DECIMAL(15, 2),
    customer_name VARCHAR(200),
    winning_rate DECIMAL(5, 4),
    status VARCHAR(20) NOT NULL CHECK (status IN ('won', 'lost', 'withdrawn', 'pending')),
    file_path VARCHAR(500) NOT NULL,
    file_hash VARCHAR(64),
    file_size BIGINT,
    page_count INT,
    tags VARCHAR(200)[],
    summary TEXT,
    key_requirements JSONB,
    winning_factors TEXT[],
    embedding_id VARCHAR(100),
    extend_fields JSONB,
    created_by UUID REFERENCES users(id),
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    deleted_at TIMESTAMP
);

CREATE INDEX idx_tenders_title ON historical_tenders(title);
CREATE INDEX idx_tenders_industry ON historical_tenders(industry);
CREATE INDEX idx_tenders_status ON historical_tenders(status);
CREATE INDEX idx_tenders_amount ON historical_tenders(amount_range);
CREATE INDEX idx_tenders_created_at ON historical_tenders(created_at);
```

**设计说明**：历史标书记录中标/未中标结果，winning_rate字段可计算公司整体中标率。key_requirements存储标书关键技术要求，便于后续检索匹配。embedding_id支持语义相似度查找。

#### 3.2.4 企业资质表（credentials）

```sql
CREATE TABLE credentials (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(200) NOT NULL,
    type VARCHAR(50) NOT NULL CHECK (type IN ('certificate', 'license', 'award', 'patent', 'other')),
    credential_no VARCHAR(100),
    issuing_authority VARCHAR(200),
    issue_date DATE,
    valid_from DATE,
    valid_to DATE,
    is_perpetual BOOLEAN NOT NULL DEFAULT FALSE,
    file_path VARCHAR(500),
    file_hash VARCHAR(64),
    description TEXT,
    tags VARCHAR(200)[],
    extend_fields JSONB,
    created_by UUID REFERENCES users(id),
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    deleted_at TIMESTAMP
);

CREATE INDEX idx_credentials_type ON credentials(type);
CREATE INDEX idx_credentials_validity ON credentials(valid_to);
CREATE INDEX idx_credentials_name ON credentials(name);
```

**设计说明**：资质表区分证书、许可证、奖项、专利等类型，is_perpetual字段标识是否长期有效。系统自动检查即将过期的资质并提醒。

---

### 3.3 标书解析模块

#### 3.3.1 应标任务表（tender_tasks）

```sql
CREATE TABLE tender_tasks (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tender_name VARCHAR(300) NOT NULL,
    tender_no VARCHAR(100),
    source_file_path VARCHAR(500),
    file_hash VARCHAR(64),
    industry VARCHAR(50),
    project_type VARCHAR(50),
    estimated_amount DECIMAL(15, 2),
    deadline DATE,
    status VARCHAR(20) NOT NULL DEFAULT 'pending' CHECK (status IN ('pending', 'analyzing', 'generating', 'reviewing', 'completed', 'cancelled')),
    priority VARCHAR(20) DEFAULT 'normal' CHECK (priority IN ('low', 'normal', 'high', 'urgent')),
    assigned_to UUID REFERENCES users(id),
    created_by UUID REFERENCES users(id),
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    completed_at TIMESTAMP,
    deleted_at TIMESTAMP
);

CREATE INDEX idx_tasks_status ON tender_tasks(status);
CREATE INDEX idx_tasks_assignee ON tender_tasks(assigned_to);
CREATE INDEX idx_tasks_deadline ON tender_tasks(deadline);
CREATE INDEX idx_tasks_priority ON tender_tasks(priority);
CREATE INDEX idx_tasks_created_at ON tender_tasks(created_at);
```

#### 3.3.2 标书解析结果表（tender_analysis）

```sql
CREATE TABLE tender_analysis (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    task_id UUID NOT NULL REFERENCES tender_tasks(id) ON DELETE CASCADE,
    project_overview JSONB,
    technical_requirements JSONB NOT NULL DEFAULT '[]',
    business_requirements JSONB NOT NULL DEFAULT '[]',
    credential_requirements JSONB NOT NULL DEFAULT '[]',
    score_criteria JSONB NOT NULL DEFAULT '[]',
    compliance_check JSONB,
    parsing_confidence DECIMAL(4, 3),
    parsing_errors JSONB,
    human_verified BOOLEAN NOT NULL DEFAULT FALSE,
    verified_by UUID REFERENCES users(id),
    verified_at TIMESTAMP,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_analysis_task ON tender_analysis(task_id);
CREATE INDEX idx_analysis_verified ON tender_analysis(human_verified);
```

**设计说明**：technical_requirements等字段采用JSON数组存储，每个元素包含要求项、详情、重要性等字段。human_verified标记人工校正状态，校正后的数据作为AI学习样本。

---

### 3.4 应标生成模块

#### 3.4.1 应标文档表（tender_documents）

```sql
CREATE TABLE tender_documents (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    task_id UUID NOT NULL REFERENCES tender_tasks(id) ON DELETE CASCADE,
    doc_type VARCHAR(30) NOT NULL CHECK (doc_type IN ('technical', 'business', 'deviation', 'combined')),
    title VARCHAR(300) NOT NULL,
    content HTML_TYPE,
    content_json JSONB,
    version INT NOT NULL DEFAULT 1,
    status VARCHAR(20) NOT NULL DEFAULT 'draft' CHECK (status IN ('draft', 'reviewing', 'approved', 'rejected', 'submitted')),
    approved_by UUID REFERENCES users(id),
    approved_at TIMESTAMP,
    rejection_reason TEXT,
    export_count INT NOT NULL DEFAULT 0,
    created_by UUID REFERENCES users(id),
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    submitted_at TIMESTAMP,
    deleted_at TIMESTAMP
);

CREATE INDEX idx_docs_task ON tender_documents(task_id);
CREATE INDEX idx_docs_type ON tender_documents(doc_type);
CREATE INDEX idx_docs_status ON tender_documents(status);
CREATE INDEX idx_docs_version ON tender_documents(version);
```

#### 3.4.2 文档版本历史表（document_versions）

```sql
CREATE TABLE document_versions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    document_id UUID NOT NULL REFERENCES tender_documents(id) ON DELETE CASCADE,
    version INT NOT NULL,
    content HTML_TYPE,
    content_json JSONB,
    change_summary TEXT,
    created_by UUID REFERENCES users(id),
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_versions_doc ON document_versions(document_id, version);
```

---

### 3.5 智能报价模块

#### 3.5.1 报价单主表（quotations）

```sql
CREATE TABLE quotations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    project_name VARCHAR(300) NOT NULL,
    customer_name VARCHAR(200),
    customer_contact VARCHAR(100),
    customer_phone VARCHAR(20),
    version VARCHAR(20) NOT NULL DEFAULT 'basic' CHECK (version IN ('basic', 'standard', 'premium', 'custom')),
    version_name VARCHAR(50),
    currency VARCHAR(10) NOT NULL DEFAULT 'CNY',
    subtotal DECIMAL(15, 2) NOT NULL DEFAULT 0,
    discount_amount DECIMAL(15, 2) NOT NULL DEFAULT 0,
    discount_rate DECIMAL(5, 4),
    tax_amount DECIMAL(15, 2) NOT NULL DEFAULT 0,
    tax_rate DECIMAL(5, 4) NOT NULL DEFAULT 0.06,
    total_amount DECIMAL(15, 2) NOT NULL DEFAULT 0,
    status VARCHAR(20) NOT NULL DEFAULT 'draft' CHECK (status IN ('draft', 'reviewing', 'approved', 'rejected', 'submitted', 'archived')),
    valid_until DATE,
    notes TEXT,
    created_by UUID REFERENCES users(id),
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    submitted_at TIMESTAMP,
    deleted_at TIMESTAMP
);

CREATE INDEX idx_quotations_project ON quotations(project_name);
CREATE INDEX idx_quotations_customer ON quotations(customer_name);
CREATE INDEX idx_quotations_version ON quotations(version);
CREATE INDEX idx_quotations_status ON quotations(status);
CREATE INDEX idx_quotations_created_at ON quotations(created_at);
```

#### 3.5.2 报价明细表（quotation_items）

```sql
CREATE TABLE quotation_items (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    quotation_id UUID NOT NULL REFERENCES quotations(id) ON DELETE CASCADE,
    product_id UUID REFERENCES products(id),
    product_name VARCHAR(200) NOT NULL,
    product_model VARCHAR(100),
    unit VARCHAR(20) DEFAULT '套',
    quantity INT NOT NULL DEFAULT 1 CHECK (quantity > 0),
    unit_price DECIMAL(12, 2) NOT NULL,
    discount_rate DECIMAL(5, 4) DEFAULT 0,
    discount_amount DECIMAL(12, 2) DEFAULT 0,
    subtotal DECIMAL(12, 2) NOT NULL,
    remark TEXT,
    sort_order INT NOT NULL DEFAULT 0,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_items_quotation ON quotation_items(quotation_id);
CREATE INDEX idx_items_product ON quotation_items(product_id);
```

**设计说明**：报价明细冗余存储产品名称和型号，确保产品信息变更不影响历史报价。discount_amount和discount_rate双字段记录折扣，支持按金额或按比例优惠。

#### 3.5.3 报价对话会话表（quotation_sessions）

```sql
CREATE TABLE quotation_sessions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id),
    project_name VARCHAR(300),
    status VARCHAR(20) NOT NULL DEFAULT 'active' CHECK (status IN ('active', 'converted', 'cancelled')),
    conversation JSONB NOT NULL DEFAULT '[]',
    suggested_products JSONB NOT NULL DEFAULT '[]',
    quotation_id UUID REFERENCES quotations(id),
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    ended_at TIMESTAMP
);

CREATE INDEX idx_sessions_user ON quotation_sessions(user_id);
CREATE INDEX idx_sessions_status ON quotation_sessions(status);
CREATE INDEX idx_sessions_created_at ON quotation_sessions(created_at);
```

---

### 3.6 工作流与协作模块

#### 3.6.1 文档评论表（document_comments）

```sql
CREATE TABLE document_comments (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    document_id UUID NOT NULL REFERENCES tender_documents(id) ON DELETE CASCADE,
    parent_id UUID REFERENCES document_comments(id),
    user_id UUID NOT NULL REFERENCES users(id),
    content TEXT NOT NULL,
    position_start INT,
    position_end INT,
    mention_users UUID[],
    status VARCHAR(20) NOT NULL DEFAULT 'active' CHECK (status IN ('active', 'resolved', 'deleted')),
    resolved_by UUID REFERENCES users(id),
    resolved_at TIMESTAMP,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_comments_doc ON document_comments(document_id);
CREATE INDEX idx_comments_parent ON document_comments(parent_id);
CREATE INDEX idx_comments_user ON document_comments(user_id);
```

#### 3.6.2 消息通知表（notifications）

```sql
CREATE TABLE notifications (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id),
    type VARCHAR(30) NOT NULL CHECK (type IN ('task_assigned', 'task_completed', 'document_approved', 'document_rejected', 'comment_mentioned', 'deadline_reminder', 'system_notice')),
    title VARCHAR(200) NOT NULL,
    content TEXT,
    link_type VARCHAR(30),
    link_id UUID,
    is_read BOOLEAN NOT NULL DEFAULT FALSE,
    read_at TIMESTAMP,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_notif_user ON notifications(user_id, is_read);
CREATE INDEX idx_notif_created ON notifications(created_at);
```

---

## 4. 向量数据库设计

### 4.1 向量集合规划

| 集合名称 | 维度 | 用途 | 索引类型 |
|----------|------|------|----------|
| products_vector | 1536 | 产品语义检索 | IVF_FLAT |
| tenders_vector | 1536 | 历史标书相似匹配 | IVF_FLAT |
| documents_vector | 1536 | 应标文档检索 | IVF_FLAT |

### 4.2 元数据字段

```json
{
  "product_id": "uuid",
  "name": "string",
  "category": "string",
  "tags": ["string"]
}
```

---

## 5. 缓存策略

### 5.1 Redis缓存设计

| 缓存键 | 类型 | 过期时间 | 说明 |
|--------|------|----------|------|
| user:session:{user_id} | String | 24h | 用户会话 |
| product:category:{category} | Hash | 1h | 产品分类缓存 |
| product:detail:{product_id} | Hash | 30min | 产品详情缓存 |
| quotation:session:{session_id} | Hash | 2h | 报价对话会话 |
| tender:analysis:{task_id} | Hash | 24h | 标书解析结果缓存 |
| stats:overview | Hash | 5min | 统计数据缓存 |
| rate:limit:{user_id}:{api} | String | 1min | 接口限流计数 |

---

## 6. 数据迁移与初始化

### 6.1 初始数据

系统初始数据包括：预置角色（4个）、默认管理员账户、系统配置参数、基础产品分类。客户数据（产品、报价、历史标书、资质）由数据导入功能批量录入。

### 6.2 数据备份策略

| 备份类型 | 频率 | 保留时间 | 存储位置 |
|----------|------|----------|----------|
| 全量备份 | 每周 | 90天 | 冷存储 |
| 增量备份 | 每日 | 30天 | 热存储 |
| 事务日志 | 实时 | 7天 | 本地+远程 |

---

*本数据库设计文档定义了系统核心数据模型，实际开发中可能根据业务需求进行调整。*