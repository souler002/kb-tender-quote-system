import { useEffect, useState } from 'react'
import { useParams } from 'react-router-dom'
import { Card, Descriptions, Table, Button, Tag, message, Space } from 'antd'
import { ExportOutlined, EditOutlined } from '@ant-design/icons'
import { quotationsApi } from '@/api'

export default function QuotationDetail() {
  const { id } = useParams<{ id: string }>()
  const [loading, setLoading] = useState(false)
  const [quotation, setQuotation] = useState<any>(null)
  
  useEffect(() => {
    if (id) {
      fetchQuotation()
    }
  }, [id])
  
  const fetchQuotation = async () => {
    setLoading(true)
    try {
      const res = await quotationsApi.get(id!)
      setQuotation(res.data)
    } catch (error) {
      message.error('获取报价详情失败')
    } finally {
      setLoading(false)
    }
  }
  
  if (!quotation) return <div>加载中...</div>
  
  const statusColors: Record<string, string> = {
    draft: 'default',
    reviewing: 'processing',
    approved: 'success',
    rejected: 'error',
    submitted: 'blue',
    archived: 'default',
  }
  
  const itemColumns = [
    { title: '序号', render: (_: any, __: any, index: number) => index + 1 },
    { title: '产品名称', dataIndex: 'product_name', key: 'product_name' },
    { title: '型号', dataIndex: 'product_model', key: 'product_model' },
    { title: '单位', dataIndex: 'unit', key: 'unit' },
    { title: '数量', dataIndex: 'quantity', key: 'quantity' },
    { title: '单价', dataIndex: 'unit_price', key: 'unit_price', render: (v: number) => `¥${v}` },
    { title: '折扣率', dataIndex: 'discount_rate', key: 'discount_rate', render: (v: number) => v ? `${(v * 100).toFixed(0)}%` : '-' },
    { title: '小计', dataIndex: 'subtotal', key: 'subtotal', render: (v: number) => `¥${v.toFixed(2)}` },
    { title: '备注', dataIndex: 'remark', key: 'remark' },
  ]
  
  return (
    <div>
      <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 16 }}>
        <h1 className="page-title" style={{ marginBottom: 0 }}>{quotation.project_name}</h1>
        <Space>
          <Button icon={<EditOutlined />}>编辑</Button>
          <Button type="primary" icon={<ExportOutlined />}>导出</Button>
        </Space>
      </div>
      
      <Card title="基本信息" style={{ marginBottom: 16 }}>
        <Descriptions bordered column={3}>
          <Descriptions.Item label="项目名称">{quotation.project_name}</Descriptions.Item>
          <Descriptions.Item label="客户名称">{quotation.customer_name}</Descriptions.Item>
          <Descriptions.Item label="版本">{quotation.version}</Descriptions.Item>
          <Descriptions.Item label="联系人">{quotation.customer_contact}</Descriptions.Item>
          <Descriptions.Item label="联系电话">{quotation.customer_phone}</Descriptions.Item>
          <Descriptions.Item label="状态">
            <Tag color={statusColors[quotation.status]}>{quotation.status}</Tag>
          </Descriptions.Item>
          <Descriptions.Item label="有效期">{quotation.valid_until || '-'}</Descriptions.Item>
          <Descriptions.Item label="创建时间">{quotation.created_at}</Descriptions.Item>
        </Descriptions>
      </Card>
      
      <Card title="报价明细">
        <Table
          columns={itemColumns}
          dataSource={quotation.items}
          rowKey="id"
          pagination={false}
          summary={() => (
            <Table.Summary>
              <Table.Summary.Row>
                <Table.Summary.Cell colSpan={6}>合计</Table.Summary.Cell>
                <Table.Summary.Cell>
                  <strong>¥{quotation.subtotal.toFixed(2)}</strong>
                </Table.Summary.Cell>
                <Table.Summary.Cell />
              </Table.Summary.Row>
              <Table.Summary.Row>
                <Table.Summary.Cell colSpan={6}>折扣金额</Table.Summary.Cell>
                <Table.Summary.Cell>
                  -¥{quotation.discount_amount.toFixed(2)}
                </Table.Summary.Cell>
                <Table.Summary.Cell />
              </Table.Summary.Row>
              <Table.Summary.Row>
                <Table.Summary.Cell colSpan={6}>税额 ({quotation.tax_rate * 100}%)</Table.Summary.Cell>
                <Table.Summary.Cell>
                  +¥{quotation.tax_amount.toFixed(2)}
                </Table.Summary.Cell>
                <Table.Summary.Cell />
              </Table.Summary.Row>
              <Table.Summary.Row>
                <Table.Summary.Cell colSpan={6}>
                  <strong>总价</strong>
                </Table.Summary.Cell>
                <Table.Summary.Cell>
                  <strong style={{ fontSize: 18, color: '#1890ff' }}>
                    ¥{quotation.total_amount.toFixed(2)}
                  </strong>
                </Table.Summary.Cell>
                <Table.Summary.Cell />
              </Table.Summary.Row>
            </Table.Summary>
          )}
        />
      </Card>
    </div>
  )
}