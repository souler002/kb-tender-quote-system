# 六更石智能知识库+应标报价系统 - API接口设计

## 文档信息

| 属性 | 内容 |
|------|------|
| 项目名称 | 六更石智能知识库+应标报价系统 |
| 文档类型 | API接口设计 |
| 版本 | v1.0 |

---

## 1. API设计原则

### 1.1 设计规范

- 遵循RESTful API设计风格
- 使用OpenAPI 3.0规范定义接口
- 统一响应格式
- 遵循HTTP动词语义
- 支持分页、过滤、排序

### 1.2 认证方式

- 采用JWT Token认证
- Token有效期: 24小时 (可配置)
- 刷新Token机制

### 1.3 错误处理

```json
{
  "code": "ERROR_CODE",
  "message": "错误描述",
  "details": {}
}
```

---

## 2. 认证模块 API

### 2.1 用户登录

```
POST /api/v1/auth/login
```

**请求体:**
```json
{
  "username": "string",
  "password": "string"
}
```

**响应:**
```json
{
  "access_token": "string",
  "refresh_token": "string",
  "token_type": "Bearer",
  "expires_in": 86400,
  "user": {
    "id": "uuid",
    "username": "string",
    "role": "admin",
    "email": "string"
  }
}
```

### 2.2 刷新Token

```
POST /api/v1/auth/refresh
```

**请求头:**
```
Authorization: Bearer <refresh_token>
```

### 2.3 用户登出

```
POST /api/v1/auth/logout
```

---

## 3. 用户与权限模块 API

### 3.1 用户管理

#### 获取用户列表
```
GET /api/v1/users
```

**查询参数:**
| 参数 | 类型 | 说明 |
|------|------|------|
| page | int | 页码 (默认1) |
| page_size | int | 每页数量 (默认20) |
| role | string | 角色筛选 |
| keyword | string | 关键字搜索 |

#### 创建用户
```
POST /api/v1/users
```

#### 更新用户
```
PUT /api/v1/users/{user_id}
```

#### 删除用户
```
DELETE /api/v1/users/{user_id}
```

### 3.2 角色与权限

#### 获取角色列表
```
GET /api/v1/roles
```

#### 获取权限列表
```
GET /api/v1/permissions
```

#### 分配角色
```
POST /api/v1/users/{user_id}/roles
```

---

## 4. 知识库模块 API

### 4.1 产品资料管理

#### 获取产品列表
```
GET /api/v1/products
```

**查询参数:**
| 参数 | 类型 | 说明 |
|------|------|------|
| page | int | 页码 |
| page_size | int | 每页数量 |
| category | string | 产品类别 |
| keyword | string | 关键字搜索 |

#### 产品详情
```
GET /api/v1/products/{product_id}
```

#### 创建产品
```
POST /api/v1/products
```

**请求体:**
```json
{
  "name": "string",
  "model": "string",
  "category": "string",
  "specs": {
    "param1": "value1",
    "param2": "value2"
  },
  "scenario": "string",
  "vendor": "string"
}
```

#### 批量导入产品
```
POST /api/v1/products/import
```

**请求体:** (multipart/form-data)
- file: Excel文件

#### 更新产品
```
PUT /api/v1/products/{product_id}
```

#### 删除产品
```
DELETE /api/v1/products/{product_id}
```

### 4.2 产品报价管理

#### 获取报价列表
```
GET /api/v1/product-prices
```

#### 创建报价
```
POST /api/v1/product-prices
```

**请求体:**
```json
{
  "product_id": "uuid",
  "price_type": "standard",
  "unit_price": 1000.00,
  "valid_from": "2026-01-01",
  "valid_to": "2026-12-31",
  "customer_level": "vip"
}
```

#### 批量设置报价
```
POST /api/v1/product-prices/batch
```

#### 历史报价查询
```
GET /api/v1/product-prices/history/{product_id}
```

### 4.3 历史标书管理

#### 获取历史标书列表
```
GET /api/v1/historical-tenders
```

**查询参数:**
| 参数 | 类型 | 说明 |
|------|------|------|
| page | int | 页码 |
| industry | string | 行业 |
| project_type | string | 项目类型 |
| amount_range | string | 金额区间 |
| status | string | 中标状态 |

#### 标书详情
```
GET /api/v1/historical-tenders/{tender_id}
```

#### 上传历史标书
```
POST /api/v1/historical-tenders
```

**请求体:** (multipart/form-data)
- file: 标书文件
- title: 标题
- industry: 行业
- project_type: 项目类型
- amount_range: 金额区间

#### 删除历史标书
```
DELETE /api/v1/historical-tenders/{tender_id}
```

### 4.4 企业资质管理

#### 获取资质列表
```
GET /api/v1/credentials
```

#### 资质详情
```
GET /api/v1/credentials/{credential_id}
```

#### 创建资质
```
POST /api/v1/credentials
```

#### 更新资质
```
PUT /api/v1/credentials/{credential_id}
```

#### 删除资质
```
DELETE /api/v1/credentials/{credential_id}
```

---

## 5. 标书解析模块 API

### 5.1 标书解析

#### 上传标书并解析
```
POST /api/v1/tenders/analyze
```

**请求体:** (multipart/form-data)
- file: 招标文件 (PDF/Word)
- auto_parse: boolean (是否自动解析)

**响应:**
```json
{
  "task_id": "uuid",
  "status": "processing",
  "message": "文件已上传，开始解析"
}
```

#### 获取解析结果
```
GET /api/v1/tenders/{task_id}/analysis
```

**响应:**
```json
{
  "id": "uuid",
  "project_overview": {
    "name": "项目名称",
    "budget": "预算金额",
    "timeline": "工期"
  },
  "technical_requirements": [
    {
      "item": "要求项",
      "detail": "详细要求"
    }
  ],
  "business_requirements": [...],
  "credential_requirements": [...],
  "score_criteria": [...],
  "deadline": "2026-05-15",
  "created_at": "timestamp"
}
```

#### 更新解析结果
```
PUT /api/v1/tenders/{task_id}/analysis
```

### 5.2 合规性检查

#### 执行合规检查
```
POST /api/v1/tenders/{task_id}/compliance-check
```

**响应:**
```json
{
  "task_id": "uuid",
  "compliance_status": "partial_pass",
  "matched_credentials": [...],
  "missing_credentials": [
    {
      "required": "资质要求",
      "suggestion": "建议"
    }
  ]
}
```

### 5.3 相似案例推荐

#### 获取相似标书
```
GET /api/v1/tenders/{task_id}/similar-cases
```

**查询参数:**
| 参数 | 类型 | 说明 |
|------|------|------|
| limit | int | 返回数量 (默认5) |

**响应:**
```json
{
  "tender_id": "uuid",
  "similar_cases": [
    {
      "id": "uuid",
      "title": "历史标书标题",
      "similarity": 0.85,
      "industry": "string",
      "project_type": "string"
    }
  ]
}
```

---

## 6. 应标生成模块 API

### 6.1 技术方案生成

#### 生成技术方案
```
POST /api/v1/tenders/{task_id}/generate/technical
```

**请求体:**
```json
{
  "include_sections": ["system_architecture", "product_intro", "parameter_response"],
  "reference_tenders": ["uuid1", "uuid2"]
}
```

**响应:**
```json
{
  "task_id": "uuid",
  "status": "generating",
  "estimated_time": 30
}
```

#### 获取技术方案
```
GET /api/v1/tenders/{task_id}/technical-proposal
```

### 6.2 商务方案生成

#### 生成商务方案
```
POST /api/v1/tenders/{task_id}/generate/business
```

**请求体:**
```json
{
  "include_sections": ["company_intro", "credentials", "performance", " warranty"],
  "reference_credentials": ["uuid1"]
}
```

### 6.3 技术偏差表生成

#### 生成偏差表
```
POST /api/v1/tenders/{task_id}/generate/deviation-table
```

**响应:**
```json
{
  "task_id": "uuid",
  "deviation_table": [
    {
      "requirement": "要求项",
      "response": "响应",
      "deviation_type": "full_match | partial_match | no_match",
      "notes": "备注"
    }
  ]
}
```

### 6.4 应标文档管理

#### 获取应标文档列表
```
GET /api/v1/tender-documents
```

#### 获取文档详情
```
GET /api/v1/tender-documents/{doc_id}
```

#### 更新文档内容
```
PUT /api/v1/tender-documents/{doc_id}/content
```

**请求体:**
```json
{
  "content": "HTML内容",
  "version_note": "版本说明"
}
```

#### 获取版本历史
```
GET /api/v1/tender-documents/{doc_id}/versions
```

#### 对比版本
```
GET /api/v1/tender-documents/{doc_id}/compare
```

**查询参数:**
| 参数 | 类型 | 说明 |
|------|------|------|
| version1 | int | 版本1 |
| version2 | int | 版本2 |

### 6.5 文档导出

#### 导出Word
```
POST /api/v1/tender-documents/{doc_id}/export/word
```

**请求体:**
```json
{
  "template": "default",
  "include_cover": true,
  "header_footer": true
}
```

#### 导出PDF
```
POST /api/v1/tender-documents/{doc_id}/export/pdf
```

---

## 7. 智能报价模块 API

### 7.1 AI对话式报价

#### 发起报价对话
```
POST /api/v1/quotations/chat
```

**请求体:**
```json
{
  "message": "需要50路视频监控+人脸识别门禁一套",
  "project_name": "项目名称",
  "context": {}
}
```

**响应:**
```json
{
  "session_id": "uuid",
  "response": {
    "suggested_products": [
      {
        "product_id": "uuid",
        "name": "产品名称",
        "reason": "推荐原因",
        "quantity": 50
      }
    ],
    "quotation_draft": {
      "items": [...],
      "estimated_total": 150000
    }
  }
}
```

#### 继续对话
```
POST /api/v1/quotations/chat/{session_id}/continue
```

**请求体:**
```json
{
  "message": "再加10个硬盘"
}
```

#### 确认报价单
```
POST /api/v1/quotations/chat/{session_id}/confirm
```

### 7.2 产品检索

#### 搜索产品
```
GET /api/v1/products/search
```

**查询参数:**
| 参数 | 类型 | 说明 |
|------|------|------|
| q | string | 搜索关键词 |
| category | string | 类别 |
| scenario | string | 场景 |
| page | int | 页码 |
| limit | int | 数量 |

### 7.3 报价单管理

#### 获取报价单列表
```
GET /api/v1/quotations
```

**查询参数:**
| 参数 | 类型 | 说明 |
|------|------|------|
| page | int | 页码 |
| project_name | string | 项目名称 |
| customer_name | string | 客户名称 |
| status | string | 状态 |

#### 报价单详情
```
GET /api/v1/quotations/{quotation_id}
```

#### 创建报价单
```
POST /api/v1/quotations
```

**请求体:**
```json
{
  "project_name": "string",
  "customer_name": "string",
  "version": "basic",
  "items": [
    {
      "product_id": "uuid",
      "quantity": 10,
      "unit_price": 1000,
      "discount": 0.1,
      "remark": "备注"
    }
  ]
}
```

#### 更新报价单
```
PUT /api/v1/quotations/{quotation_id}
```

#### 添加报价明细
```
POST /api/v1/quotations/{quotation_id}/items
```

#### 删除报价明细
```
DELETE /api/v1/quotations/{quotation_id}/items/{item_id}
```

### 7.4 多版本报价

#### 创建新版本
```
POST /api/v1/quotations/{quotation_id}/versions
```

**请求体:**
```json
{
  "version": "standard",
  "base_version": "basic"
}
```

#### 获取版本列表
```
GET /api/v1/quotations/{quotation_id}/versions
```

### 7.5 报价导出

#### 导出Excel
```
POST /api/v1/quotations/{quotation_id}/export/excel
```

**请求体:**
```json
{
  "template": "standard",
  "include_logo": true,
  "signature_position": "bottom_right"
}
```

#### 导出PDF
```
POST /api/v1/quotations/{quotation_id}/export/pdf
```

### 7.6 历史报价查询

#### 搜索历史报价
```
GET /api/v1/quotations/history
```

**查询参数:**
| 参数 | 类型 | 说明 |
|------|------|------|
| project_name | string | 项目名称 |
| start_date | string | 开始日期 |
| end_date | string | 结束日期 |
| amount_min | int | 最小金额 |
| amount_max | int | 最大金额 |
| industry | string | 行业 |

#### 复制历史报价
```
POST /api/v1/quotations/history/{quotation_id}/copy
```

---

## 8. 工作流与协作模块 API

### 8.1 应标任务管理

#### 获取任务列表
```
GET /api/v1/tasks
```

**查询参数:**
| 参数 | 类型 | 说明 |
|------|------|------|
| page | int | 页码 |
| status | string | 状态 |
| assigned_to | uuid | 负责人 |
| deadline_from | string | 截止日期起 |
| deadline_to | string | 截止日期止 |

#### 创建任务
```
POST /api/v1/tasks
```

**请求体:**
```json
{
  "tender_name": "string",
  "file_path": "string",
  "assigned_to": "uuid",
  "deadline": "2026-05-15",
  "priority": "high"
}
```

#### 更新任务
```
PUT /api/v1/tasks/{task_id}
```

#### 更新任务状态
```
PATCH /api/v1/tasks/{task_id}/status
```

**请求体:**
```json
{
  "status": "processing"
}
```

### 8.2 在线评审

#### 添加评论
```
POST /api/v1/documents/{doc_id}/comments
```

**请求体:**
```json
{
  "content": "建议修改...",
  "position": {
    "start": 100,
    "end": 150
  },
  "mentions": ["user_id1"]
}
```

#### 获取评论列表
```
GET /api/v1/documents/{doc_id}/comments
```

#### 回复评论
```
POST /api/v1/comments/{comment_id}/replies
```

#### 审核通过
```
POST /api/v1/documents/{doc_id}/approve
```

**请求体:**
```json
{
  "comment": "审核通过"
}
```

### 8.3 消息通知

#### 获取通知列表
```
GET /api/v1/notifications
```

#### 标记已读
```
POST /api/v1/notifications/{notification_id}/read
```

#### 全部已读
```
POST /api/v1/notifications/read-all
```

---

## 9. 系统管理模块 API

### 9.1 系统统计

#### 获取统计数据
```
GET /api/v1/statistics/overview
```

**响应:**
```json
{
  "tender_count": {
    "total": 100,
    "this_month": 15,
    "trend": "up"
  },
  "quotation_count": {
    "total": 200,
    "this_month": 30
  },
  "knowledge_usage": {
    "product_count": 500,
    "tender_count": 100,
    "credential_count": 50
  },
  "user_activity": {
    "active_users": 20,
    "online_users": 5
  }
}
```

### 9.2 操作日志

#### 获取日志列表
```
GET /api/v1/logs
```

**查询参数:**
| 参数 | 类型 | 说明 |
|------|------|------|
| page | int | 页码 |
| user_id | uuid | 用户 |
| action | string | 操作类型 |
| start_date | string | 开始日期 |
| end_date | string | 结束日期 |

---

## 10. 公共接口

### 10.1 文件上传

```
POST /api/v1/files/upload
```

**请求体:** (multipart/form-data)
- file: 文件
- category: 类别 (tender, product, credential)

**响应:**
```json
{
  "file_id": "uuid",
  "file_path": "string",
  "file_name": "string",
  "file_size": 1024000,
  "mime_type": "application/pdf"
}
```

### 10.2 文件下载

```
GET /api/v1/files/{file_id}/download
```

### 10.3 文件预览

```
GET /api/v1/files/{file_id}/preview
```

---

## 错误码定义

| 错误码 | 说明 |
|--------|------|
| 400 | 请求参数错误 |
| 401 | 未授权 |
| 403 | 权限不足 |
| 404 | 资源不存在 |
| 422 | 业务逻辑错误 |
| 429 | 请求频率限制 |
| 500 | 服务器内部错误 |
| 503 | 服务不可用 |

---

*本API设计文档将根据实际开发情况进行迭代更新。*