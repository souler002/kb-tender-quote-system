import { useEffect, useState } from 'react'
import { useParams } from 'react-router-dom'
import { Card, Descriptions, Button, Tabs, Table, Tag, message, Upload } from 'antd'
import { UploadOutlined, PlayCircleOutlined } from '@ant-design/icons'
import { tendersApi } from '@/api'

export default function TenderDetail() {
  const { id } = useParams<{ id: string }>()
  const [loading, setLoading] = useState(false)
  const [task, setTask] = useState<any>(null)
  
  useEffect(() => {
    if (id) {
      fetchTask()
    }
  }, [id])
  
  const fetchTask = async () => {
    setLoading(true)
    try {
      const res = await tendersApi.getTask(id!)
      setTask(res.data)
    } catch (error) {
      message.error('获取任务详情失败')
    } finally {
      setLoading(false)
    }
  }
  
  const handleAnalyze = async () => {
    message.info('请上传招标文件进行解析')
    // TODO: 实现文件上传和解析
  }
  
  if (!task) return <div>加载中...</div>
  
  const statusColors: Record<string, string> = {
    pending: 'default',
    analyzing: 'processing',
    generating: 'warning',
    reviewing: 'orange',
    completed: 'success',
    cancelled: 'red',
  }
  
  const tabItems = [
    {
      key: 'basic',
      label: '基本信息',
      children: (
        <Card>
          <Descriptions bordered column={2}>
            <Descriptions.Item label="标书名称">{task.tender_name}</Descriptions.Item>
            <Descriptions.Item label="标书编号">{task.tender_no}</Descriptions.Item>
            <Descriptions.Item label="行业">{task.industry}</Descriptions.Item>
            <Descriptions.Item label="项目类型">{task.project_type}</Descriptions.Item>
            <Descriptions.Item label="预算金额">{task.estimated_amount ? `¥${task.estimated_amount.toLocaleString()}` : '-'}</Descriptions.Item>
            <Descriptions.Item label="截止日期">{task.deadline}</Descriptions.Item>
            <Descriptions.Item label="状态">
              <Tag color={statusColors[task.status]}>{task.status}</Tag>
            </Descriptions.Item>
            <Descriptions.Item label="优先级">
              <Tag color={task.priority === 'urgent' ? 'red' : 'blue'}>{task.priority}</Tag>
            </Descriptions.Item>
          </Descriptions>
        </Card>
      ),
    },
    {
      key: 'analysis',
      label: '解析结果',
      children: (
        <Card>
          <div style={{ textAlign: 'center', padding: 40 }}>
            <p>暂未进行标书解析</p>
            <Button type="primary" icon={<UploadOutlined />} onClick={handleAnalyze}>
              上传招标文件进行解析
            </Button>
          </div>
        </Card>
      ),
    },
    {
      key: 'proposal',
      label: '应标方案',
      children: (
        <Card>
          <div style={{ textAlign: 'center', padding: 40 }}>
            <p>暂无应标方案</p>
            <Button type="primary" icon={<PlayCircleOutlined />}>
              生成应标方案
            </Button>
          </div>
        </Card>
      ),
    },
  ]
  
  return (
    <div>
      <h1 className="page-title">{task.tender_name}</h1>
      
      <Tabs items={tabItems} />
    </div>
  )
}