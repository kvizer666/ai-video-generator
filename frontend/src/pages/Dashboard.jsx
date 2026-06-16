import { useQuery } from '@tanstack/react-query'
import { useNavigate } from 'react-router-dom'
import { useAuthStore } from '../stores/authStore'
import api from '../api/client'
import { Plus, Video, LogOut, Clock, CheckCircle, Loader } from 'lucide-react'

export default function Dashboard() {
  const navigate = useNavigate()
  const { user, logout } = useAuthStore()

  const { data: projects, isLoading } = useQuery({
    queryKey: ['projects'],
    queryFn: async () => {
      const { data } = await api.get('/projects/')
      return data
    },
  })

  const handleLogout = () => {
    logout()
    navigate('/login')
  }

  const getStatusBadge = (status) => {
    const badges = {
      draft: { text: '草稿', color: 'bg-gray-100 text-gray-600' },
      script_generating: {
        text: '生成脚本中',
        color: 'bg-blue-100 text-blue-600',
      },
      assets_generating: {
        text: '生成素材中',
        color: 'bg-yellow-100 text-yellow-600',
      },
      video_composing: {
        text: '合成视频中',
        color: 'bg-purple-100 text-purple-600',
      },
      completed: { text: '已完成', color: 'bg-green-100 text-green-600' },
      failed: { text: '失败', color: 'bg-red-100 text-red-600' },
    }
    return badges[status] || badges.draft
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white shadow-sm">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4 flex justify-between items-center">
          <div className="flex items-center">
            <Video className="w-8 h-8 text-indigo-600 mr-3" />
            <h1 className="text-2xl font-bold text-gray-800">AI 视频生成器</h1>
          </div>
          <div className="flex items-center space-x-4">
            <span className="text-gray-600">你好，{user?.username}</span>
            <button
              onClick={handleLogout}
              className="flex items-center text-gray-600 hover:text-gray-800"
            >
              <LogOut className="w-5 h-5 mr-1" />
              退出
            </button>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="flex justify-between items-center mb-6">
          <h2 className="text-2xl font-semibold text-gray-800">我的项目</h2>
          <button
            onClick={() => navigate('/create')}
            className="flex items-center bg-indigo-600 text-white px-4 py-2 rounded-lg hover:bg-indigo-700 transition-colors"
          >
            <Plus className="w-5 h-5 mr-2" />
            创建新项目
          </button>
        </div>

        {isLoading ? (
          <div className="text-center py-12">
            <Loader className="w-8 h-8 animate-spin mx-auto text-indigo-600" />
            <p className="text-gray-600 mt-4">加载中...</p>
          </div>
        ) : projects?.length === 0 ? (
          <div className="text-center py-12 bg-white rounded-lg shadow">
            <Video className="w-16 h-16 mx-auto text-gray-400 mb-4" />
            <p className="text-gray-600 mb-4">还没有项目，立即创建第一个视频吧！</p>
            <button
              onClick={() => navigate('/create')}
              className="bg-indigo-600 text-white px-6 py-2 rounded-lg hover:bg-indigo-700 transition-colors"
            >
              创建项目
            </button>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {projects?.map((project) => {
              const badge = getStatusBadge(project.status)
              return (
                <div
                  key={project.id}
                  onClick={() => navigate(`/project/${project.id}`)}
                  className="bg-white rounded-lg shadow hover:shadow-lg transition-shadow cursor-pointer overflow-hidden"
                >
                  <div className="h-48 bg-gradient-to-br from-indigo-400 to-purple-500 flex items-center justify-center">
                    {project.thumbnail_path ? (
                      <img
                        src={project.thumbnail_path}
                        alt={project.title}
                        className="w-full h-full object-cover"
                      />
                    ) : (
                      <Video className="w-16 h-16 text-white opacity-50" />
                    )}
                  </div>
                  <div className="p-4">
                    <h3 className="font-semibold text-lg text-gray-800 mb-2 truncate">
                      {project.title}
                    </h3>
                    <p className="text-sm text-gray-600 mb-3 line-clamp-2">
                      {project.topic}
                    </p>
                    <div className="flex items-center justify-between">
                      <span
                        className={`px-3 py-1 rounded-full text-xs font-medium ${badge.color}`}
                      >
                        {badge.text}
                      </span>
                      {project.status === 'completed' ? (
                        <CheckCircle className="w-5 h-5 text-green-500" />
                      ) : project.progress > 0 ? (
                        <span className="text-sm text-gray-600">
                          {project.progress}%
                        </span>
                      ) : (
                        <Clock className="w-5 h-5 text-gray-400" />
                      )}
                    </div>
                  </div>
                </div>
              )
            })}
          </div>
        )}
      </main>
    </div>
  )
}
