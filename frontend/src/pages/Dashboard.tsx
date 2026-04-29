import { useEffect, useState } from 'react'
import { Card, Row, Col, Statistic, Table, Tag, Space } from 'antd'
import {
  AppstoreOutlined,
  FileTextOutlined,
  DollarOutlined,
  TeamOutlined,
  RiseOutlined,
  FallOutlined,
} from '@ant-design/icons'
import { useNavigate } from 'react-router-dom'

interface DashboardData {
  productCount: number
  tenderCount: number
  quotationCount: number
  userCount: number
  recentTenders: any[]
  recentQuotations: any[]
}

export default function Dashboard() {
  const navigate = useNavigate()
  const [loading, setLoading] = useState(false)
  const [data, setData] = useState<DashboardData>({
    productCount: 0,
    tenderCount: 0,
    quotationCount: 0,
    userCount: 0,
    recentTenders: [],
    recentQuotations: [],
  })
  
  useEffect(() => {
    // 模拟加载数据
    setData({
      productCount: 156,
      tenderCount: 28,
      quotationCount: 45,
      userCount: 12,
      recentTenders: [
        { id: '1', tender_name: '智慧园区项目', status: 'analyzing', deadline: '2026-05-15' },
        { id: '2', tender_name: '金融监控系统', status: 'pending', deadline: '2026-05-20' },
        { id: '3', tender_name: '政府安防升级', status: 'completed', deadline: '2026-04-30' },
      ],
      recentQuotations: [
        { id: '1', project_name: 'XX园区智能化项目', total_amount: 125000, status: 'draft' },
        { id: '2', project_name: 'YY大厦安防改造', total_amount: 89000, status: 'approved' },
        { id: '3', project_name: 'ZZ企业网络加固', total_amount: 156000, status: 'submitted' },
      ],
    })
  }, [])
  
  const statusColors: Record<string, string> = {
    pending: 'default',
    analyzing: 'processing',
    generating: 'processing',
    reviewing: 'warning',
    completed: 'success',
    cancelled: 'error',
    draft: 'default',
    approved: 'success',
    submitted: 'processing',
  }
  
  const tenderColumns = [
    { title: '标书名称', dataIndex: 'tender_name', key: 'tender_name' },
    { 
      title: '状态', 
      dataIndex: 'status', 
      key: 'status',
      render: (status: string) => <Tag color={statusColors[status]}>{status}</Tag>,
    },
    { title: '截止日期', dataIndex: 'deadline', key: 'deadline' },
  ]
  
  const quotationColumns = [
    { title: '项目名称', dataIndex: 'project_name', key: 'project_name' },
    { 
      title: '金额', 
      dataIndex: 'total_amount', 
      key: 'total_amount',
      render: (amount: number) => `¥${amount.toLocaleString()}`,
    },
    { 
      title: '状态', 
      dataIndex: 'status', 
      key: 'status',
      render: (status: string) => <Tag color={statusColors[status]}>{status}</Tag>,
    },
  ]
  
  return (
    <div>
      <h1 className="page-title">仪表盘</h1>
      
      <Row gutter={[16, 16]}>
        <Col xs={24} sm={12} lg={6}>
          <Card>
            <Statistic
              title="产品数量"
              value={data.productCount}
              prefix={<AppstoreOutlined />}
              onClick={() => navigate('/products')}
              style={{ cursor: 'pointer' }}
            />
          </Card>
        </Col>
        <Col xs={24} sm={12} lg={6}>
          <Card>
            <Statistic
              title="进行中标书"
              value={data.tenderCount}
              prefix={<FileTextOutlined />}
              onClick={() => navigate('/tenders')}
              style={{ cursor: 'pointer' }}
            />
          </Card>
        </Col>
        <Col xs={24} sm={12} lg={6}>
          <Card>
            <Statistic
              title="报价单数量"
              value={data.quotationCount}
              prefix={<DollarOutlined />}
              onClick={() => navigate('/quotations')}
              style={{ cursor: 'pointer' }}
            />
          </Card>
        </Col>
        <Col xs={24} sm={12} lg={6}>
          <Card>
            <Statistic
              title="用户数量"
              value={data.userCount}
              prefix={<TeamOutlined />}
            />
          </Card>
        </Col>
      </Row>
      
      <Row gutter={[16, 16]} style={{ marginTop: 16 }}>
        <Col xs={24} lg={12}>
          <Card title="最近标书" bordered={false}>
            <Table
              dataSource={data.recentTenders}
              columns={tenderColumns}
              rowKey="id"
              size="small"
              pagination={false}
              onRow={(record) => ({
                onClick: () => navigate(`/tenders/${record.id}`),
                style: { cursor: 'pointer' },
              })}
            />
          </Card>
        </Col>
        <Col xs={24} lg={12}>
          <Card title="最近报价" bordered={false}>
            <Table
              dataSource={data.recentQuotations}
              columns={quotationColumns}
              rowKey="id"
              size="small"
              pagination={false}
              onRow={(record) => ({
                onClick: () => navigate(`/quotations/${record.id}`),
                style: { cursor: 'pointer' },
              })}
            />
          </Card>
        </Col>
      </Row>
    </div>
  )
}