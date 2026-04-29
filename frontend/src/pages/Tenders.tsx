import { useEffect, useState } from 'react'
import { Table, Button, Space, Input, Modal, Form, Select, Tag, message, Upload } from 'antd'
import { PlusOutlined, SearchOutlined, UploadOutlined } from '@ant-design/icons'
import { tendersApi } from '@/api'

export default function Tenders() {
  const [loading, setLoading] = useState(false)
  const [data, setData] = useState({ total: 0, items: [] })
  const [pagination, setPagination] = useState({ page: 1, page_size: 20 })
  const [search, setSearch] = useState('')
  const [modalVisible, setModalVisible] = useState(false)
  const [form] = Form.useForm()
  
  const fetchData = async () => {
    setLoading(true)
    try {
      const res = await tendersApi.listTasks({
        ...pagination,
      })
      setData(res.data)
    } catch (error) {
      message.error('获取标书列表失败')
    } finally {
      setLoading(false)
    }
  }
  
  useEffect(() => {
    fetchData()
  }, [pagination])
  
  const handleAdd = () => {
    form.resetFields()
    setModalVisible(true)
  }
  
  const handleSubmit = async () => {
    try {
      await form.validateFields()
      const values = await form.getFieldsValue()
      await tendersApi.createTask(values)
      message.success('创建成功')
      setModalVisible(false)
      fetchData()
    } catch (error) {
      message.error('创建失败')
    }
  }
  
  const statusColors: Record<string, string> = {
    pending: 'default',
    analyzing: 'processing',
    generating: 'warning',
    reviewing: 'orange',
    completed: 'success',
    cancelled: 'red',
  }
  
  const columns = [
    { title: '标书名称', dataIndex: 'tender_name', key: 'tender_name' },
    { title: '标书编号', dataIndex: 'tender_no', key: 'tender_no' },
    { title: '行业', dataIndex: 'industry', key: 'industry' },
    { title: '项目类型', dataIndex: 'project_type', key: 'project_type' },
    { title: '预算金额', dataIndex: 'estimated_amount', key: 'estimated_amount', render: (v: number) => v ? `¥${v.toLocaleString()}` : '-' },
    { title: '截止日期', dataIndex: 'deadline', key: 'deadline' },
    { 
      title: '状态', 
      dataIndex: 'status', 
      key: 'status',
      render: (status: string) => <Tag color={statusColors[status]}>{status}</Tag>,
    },
    { 
      title: '优先级', 
      dataIndex: 'priority', 
      key: 'priority',
      render: (p: string) => (
        <Tag color={p === 'urgent' ? 'red' : p === 'high' ? 'orange' : 'blue'}>{p}</Tag>
      ),
    },
  ]
  
  return (
    <div>
      <h1 className="page-title">标书管理</h1>
      
      <div className="table-actions">
        <Input
          placeholder="搜索标书名称"
          prefix={<SearchOutlined />}
          style={{ width: 300 }}
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          allowClear
        />
        <Button type="primary" icon={<PlusOutlined />} onClick={handleAdd}>
          新增应标任务
        </Button>
      </div>
      
      <Table
        columns={columns}
        dataSource={data.items}
        rowKey="id"
        loading={loading}
        pagination={{
          current: pagination.page,
          pageSize: pagination.page_size,
          total: data.total,
          onChange: (page, pageSize) => setPagination({ page, page_size: pageSize }),
        }}
      />
      
      <Modal
        title="新增应标任务"
        open={modalVisible}
        onOk={handleSubmit}
        onCancel={() => setModalVisible(false)}
        width={600}
      >
        <Form form={form} layout="vertical">
          <Form.Item name="tender_name" label="标书名称" rules={[{ required: true }]}>
            <Input />
          </Form.Item>
          <Form.Item name="tender_no" label="标书编号">
            <Input />
          </Form.Item>
          <Form.Item name="industry" label="行业">
            <Select>
              <Select.Option value="政府">政府</Select.Option>
              <Select.Option value="金融">金融</Select.Option>
              <Select.Option value="交通">交通</Select.Option>
              <Select.Option value="园区">园区</Select.Option>
              <Select.Option value="其他">其他</Select.Option>
            </Select>
          </Form.Item>
          <Form.Item name="project_type" label="项目类型">
            <Input />
          </Form.Item>
          <Form.Item name="estimated_amount" label="预算金额">
            <Input type="number" />
          </Form.Item>
          <Form.Item name="deadline" label="截止日期">
            <Input placeholder="YYYY-MM-DD" />
          </Form.Item>
          <Form.Item name="priority" label="优先级" initialValue="normal">
            <Select>
              <Select.Option value="low">低</Select.Option>
              <Select.Option value="normal">普通</Select.Option>
              <Select.Option value="high">高</Select.Option>
              <Select.Option value="urgent">紧急</Select.Option>
            </Select>
          </Form.Item>
        </Form>
      </Modal>
    </div>
  )
}