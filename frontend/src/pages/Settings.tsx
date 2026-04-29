import { useState, useEffect } from 'react'
import { Card, Tabs, Table, Tag, Space, Button, Modal, Form, Input, Select, message } from 'antd'
import { usersApi } from '@/api'
import { useAuthStore } from '@/stores/auth'

export default function Settings() {
  const { user } = useAuthStore()
  const [loading, setLoading] = useState(false)
  const [usersData, setUsersData] = useState({ total: 0, items: [] })
  const [modalVisible, setModalVisible] = useState(false)
  const [form] = Form.useForm()
  
  const isAdmin = user?.role === 'admin'
  
  const fetchUsers = async () => {
    if (!isAdmin) return
    setLoading(true)
    try {
      const res = await usersApi.list()
      setUsersData(res.data)
    } catch (error) {
      message.error('获取用户列表失败')
    } finally {
      setLoading(false)
    }
  }
  
  useEffect(() => {
    fetchUsers()
  }, [isAdmin])
  
  const handleAddUser = async () => {
    try {
      const values = await form.validateFields()
      await usersApi.create(values)
      message.success('创建成功')
      setModalVisible(false)
      form.resetFields()
      fetchUsers()
    } catch (error) {
      message.error('创建失败')
    }
  }
  
  const userColumns = [
    { title: '用户名', dataIndex: 'username', key: 'username' },
    { title: '真实姓名', dataIndex: 'real_name', key: 'real_name' },
    { title: '邮箱', dataIndex: 'email', key: 'email' },
    { title: '角色', dataIndex: 'role', key: 'role' },
    { 
      title: '状态', 
      dataIndex: 'status', 
      key: 'status',
      render: (status: string) => <Tag color={status === 'active' ? 'green' : 'red'}>{status}</Tag>,
    },
    { title: '最后登录', dataIndex: 'last_login_at', key: 'last_login_at', render: (v: string) => v || '-' },
  ]
  
  const tabItems = [
    {
      key: 'profile',
      label: '个人资料',
      children: (
        <Card>
          <Form layout="vertical" style={{ maxWidth: 400 }}>
            <Form.Item label="用户名">
              <Input value={user?.username} disabled />
            </Form.Item>
            <Form.Item label="真实姓名">
              <Input value={user?.real_name || ''} />
            </Form.Item>
            <Form.Item label="邮箱">
              <Input value={user?.email || ''} />
            </Form.Item>
            <Form.Item label="角色">
              <Input value={user?.role} disabled />
            </Form.Item>
            <Button type="primary">保存修改</Button>
          </Form>
        </Card>
      ),
    },
    {
      key: 'users',
      label: '用户管理',
      children: isAdmin ? (
        <Card 
          extra={<Button type="primary" onClick={() => setModalVisible(true)}>新增用户</Button>}
        >
          <Table
            columns={userColumns}
            dataSource={usersData.items}
            rowKey="id"
            loading={loading}
            pagination={false}
          />
          
          <Modal
            title="新增用户"
            open={modalVisible}
            onOk={handleAddUser}
            onCancel={() => setModalVisible(false)}
          >
            <Form form={form} layout="vertical">
              <Form.Item name="username" label="用户名" rules={[{ required: true }]}>
                <Input />
              </Form.Item>
              <Form.Item name="password" label="密码" rules={[{ required: true }]}>
                <Input.Password />
              </Form.Item>
              <Form.Item name="real_name" label="真实姓名">
                <Input />
              </Form.Item>
              <Form.Item name="email" label="邮箱">
                <Input />
              </Form.Item>
              <Form.Item name="role" label="角色" initialValue="engineer">
                <Select>
                  <Select.Option value="admin">超级管理员</Select.Option>
                  <Select.Option value="manager">知识库管理员</Select.Option>
                  <Select.Option value="engineer">售前工程师</Select.Option>
                  <Select.Option value="viewer">只读用户</Select.Option>
                </Select>
              </Form.Item>
            </Form>
          </Modal>
        </Card>
      ) : (
        <Card>
          <p>您没有管理员权限，无法管理用户。</p>
        </Card>
      ),
    },
    {
      key: 'system',
      label: '系统设置',
      children: (
        <Card>
          <p>系统配置功能开发中...</p>
        </Card>
      ),
    },
  ]
  
  return (
    <div>
      <h1 className="page-title">系统设置</h1>
      <Tabs items={tabItems} />
    </div>
  )
}