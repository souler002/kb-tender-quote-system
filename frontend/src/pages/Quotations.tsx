import { useEffect, useState } from 'react'
import { Table, Button, Space, Input, Modal, Form, Select, Tag, message, Popconfirm } from 'antd'
import { PlusOutlined, SearchOutlined, DeleteOutlined, CopyOutlined } from '@ant-design/icons'
import { quotationsApi } from '@/api'

export default function Quotations() {
  const [loading, setLoading] = useState(false)
  const [data, setData] = useState({ total: 0, items: [] })
  const [pagination, setPagination] = useState({ page: 1, page_size: 20 })
  const [search, setSearch] = useState('')
  
  const fetchData = async () => {
    setLoading(true)
    try {
      const res = await quotationsApi.list({
        ...pagination,
      })
      setData(res.data)
    } catch (error) {
      message.error('获取报价列表失败')
    } finally {
      setLoading(false)
    }
  }
  
  useEffect(() => {
    fetchData()
  }, [pagination])
  
  const handleDelete = async (id: string) => {
    try {
      await quotationsApi.delete(id)
      message.success('删除成功')
      fetchData()
    } catch (error) {
      message.error('删除失败')
    }
  }
  
  const statusColors: Record<string, string> = {
    draft: 'default',
    reviewing: 'processing',
    approved: 'success',
    rejected: 'error',
    submitted: 'blue',
    archived: 'default',
  }
  
  const columns = [
    { title: '项目名称', dataIndex: 'project_name', key: 'project_name' },
    { title: '客户名称', dataIndex: 'customer_name', key: 'customer_name' },
    { title: '版本', dataIndex: 'version', key: 'version' },
    { 
      title: '金额', 
      dataIndex: 'total_amount', 
      key: 'total_amount',
      render: (v: number) => v ? `¥${v.toLocaleString()}` : '-',
    },
    { 
      title: '状态', 
      dataIndex: 'status', 
      key: 'status',
      render: (status: string) => <Tag color={statusColors[status]}>{status}</Tag>,
    },
    { title: '创建时间', dataIndex: 'created_at', key: 'created_at' },
    {
      title: '操作',
      key: 'action',
      render: (_: any, record: any) => (
        <Space>
          <Button type="link" onClick={() => window.open(`/quotations/${record.id}`)}>
            查看
          </Button>
          <Popconfirm title="确定删除?" onConfirm={() => handleDelete(record.id)}>
            <Button type="link" danger icon={<DeleteOutlined />}>
              删除
            </Button>
          </Popconfirm>
        </Space>
      ),
    },
  ]
  
  return (
    <div>
      <h1 className="page-title">智能报价</h1>
      
      <div className="table-actions">
        <Input
          placeholder="搜索项目名称"
          prefix={<SearchOutlined />}
          style={{ width: 300 }}
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          allowClear
        />
        <Button type="primary" icon={<PlusOutlined />} onClick={() => message.info('请使用AI对话创建报价')}>
          AI对话报价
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
    </div>
  )
}