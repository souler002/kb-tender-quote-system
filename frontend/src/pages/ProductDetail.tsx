import { useEffect, useState } from 'react'
import { useParams } from 'react-router-dom'
import { Card, Descriptions, Button, Table, Tag, Modal, Form, InputNumber, message } from 'antd'
import { PlusOutlined } from '@ant-design/icons'
import { productsApi } from '@/api'

export default function ProductDetail() {
  const { id } = useParams<{ id: string }>()
  const [loading, setLoading] = useState(false)
  const [product, setProduct] = useState<any>(null)
  const [prices, setPrices] = useState([])
  const [modalVisible, setModalVisible] = useState(false)
  const [form] = Form.useForm()
  
  useEffect(() => {
    if (id) {
      fetchProduct()
      fetchPrices()
    }
  }, [id])
  
  const fetchProduct = async () => {
    setLoading(true)
    try {
      const res = await productsApi.get(id!)
      setProduct(res.data)
    } catch (error) {
      message.error('获取产品详情失败')
    } finally {
      setLoading(false)
    }
  }
  
  const fetchPrices = async () => {
    try {
      const res = await productsApi.listPrices(id!)
      setPrices(res.data)
    } catch (error) {
      message.error('获取报价失败')
    }
  }
  
  const handleAddPrice = async () => {
    try {
      const values = await form.validateFields()
      await productsApi.createPrice(id!, values)
      message.success('添加报价成功')
      setModalVisible(false)
      form.resetFields()
      fetchPrices()
    } catch (error) {
      message.error('添加报价失败')
    }
  }
  
  const priceColumns = [
    { title: '价格类型', dataIndex: 'price_type', key: 'price_type' },
    { title: '单价', dataIndex: 'unit_price', key: 'unit_price', render: (v: number) => `¥${v}` },
    { title: '单位', dataIndex: 'unit', key: 'unit' },
    { title: '生效日期', dataIndex: 'valid_from', key: 'valid_from' },
    { title: '截止日期', dataIndex: 'valid_to', key: 'valid_to' },
    { title: '客户等级', dataIndex: 'customer_level', key: 'customer_level' },
    { 
      title: '状态', 
      dataIndex: 'is_active', 
      key: 'is_active',
      render: (active: boolean) => <Tag color={active ? 'green' : 'red'}>{active ? '有效' : '无效'}</Tag>,
    },
  ]
  
  if (!product) return <div>加载中...</div>
  
  return (
    <div>
      <h1 className="page-title">{product.name}</h1>
      
      <Card title="产品信息" style={{ marginBottom: 16 }}>
        <Descriptions bordered column={2}>
          <Descriptions.Item label="型号">{product.model}</Descriptions.Item>
          <Descriptions.Item label="类别">{product.category}</Descriptions.Item>
          <Descriptions.Item label="品牌">{product.brand}</Descriptions.Item>
          <Descriptions.Item label="供应商">{product.vendor}</Descriptions.Item>
          <Descriptions.Item label="适用场景" span={2}>{product.scenario}</Descriptions.Item>
          <Descriptions.Item label="描述" span={2}>{product.description}</Descriptions.Item>
          <Descriptions.Item label="状态">
            <Tag color={product.status === 'active' ? 'green' : 'red'}>{product.status}</Tag>
          </Descriptions.Item>
        </Descriptions>
      </Card>
      
      <Card 
        title="报价信息" 
        extra={<Button icon={<PlusOutlined />} onClick={() => setModalVisible(true)}>添加报价</Button>}
      >
        <Table columns={priceColumns} dataSource={prices} rowKey="id" pagination={false} />
      </Card>
      
      <Modal title="添加报价" open={modalVisible} onOk={handleAddPrice} onCancel={() => setModalVisible(false)}>
        <Form form={form} layout="vertical">
          <Form.Item name="price_type" label="价格类型" rules={[{ required: true }]}>
            <Select>
              <Select.Option value="standard">标准价</Select.Option>
              <Select.Option value="discount">折扣价</Select.Option>
              <Select.Option value="custom">定制价</Select.Option>
              <Select.Option value="cost">成本价</Select.Option>
            </Select>
          </Form.Item>
          <Form.Item name="unit_price" label="单价" rules={[{ required: true }]}>
            <InputNumber style={{ width: '100%' }} min={0} />
          </Form.Item>
          <Form.Item name="unit" label="单位" initialValue="套">
            <Input />
          </Form.Item>
          <Form.Item name="valid_from" label="生效开始日期" rules={[{ required: true }]}>
            <Input placeholder="YYYY-MM-DD" />
          </Form.Item>
          <Form.Item name="valid_to" label="生效结束日期">
            <Input placeholder="YYYY-MM-DD" />
          </Form.Item>
        </Form>
      </Modal>
    </div>
  )
}