import { useParams, useNavigate } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import api from '../api/client'
import {
  ArrowLeft,
  Download,
  Loader,
  CheckCircle,
  XCircle,
  Clock,
} from 'lucide-react'

export default function ProjectDetail() {
  const { id } = useParams()
  const navigate = useNavigate()

  const { data: project, isLoading } = useQuery({
    queryKey: ['project', id],
    queryFn: async () => {
      const { data } = await api.get(`/projects/${id}`)
      return data
    },
    refetchInterval: (data) => {
      // 如果项目正在处理中，每5秒刷新一次
      if (
        data &&
        !['completed', 'failed'].includes(data.status)
      ) {
        return 5000
      }
      return false
    },
  })

  const getStatusIcon = () => {
    switch (project?.status) {
      case 'completed':
        return <CheckCircle className="w-6 h-6 text-green-500" />
      case 'failed':
        return <XCircle className="w-6 h-6 text-red-500" />
      default:
        return <Loader className="w-6 h-6 text-indigo-500 animate-spin" />
    }
  }

  if (isLoading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <Loader className="w-8 h-8 animate-spin text-indigo-600" />
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <div className="max-w-6xl mx-auto px-4 py-8">
        <button
          onClick={() => navigate('/')}
          className="flex items-center text-gray-600 hover:text-gray-800 mb-6"
        >
          <ArrowLeft className="w-5 h-5 mr-2" />
          返回
        </button>

        <div className="bg-white rounded-xl shadow-lg overflow-hidden">
          {/* Header */}
          <div className="bg-gradient-to-r from-indigo-500 to-purple-600 p-6 text-white">
            <div className="flex items-center justify-between">
              <div>
                <h1 className="text-3xl font-bold mb-2">{project.title}</h1>
                <p className="text-indigo-100">{project.topic}</p>
              </div>
              {getStatusIcon()}
            </div>
          </div>

          {/* Progress Bar */}
          {project.status !== 'completed' && project.status !== 'failed' && (
            <div className="p-6 border-b border-gray-200">
              <div className="flex items-center justify-between mb-2">
                <span className="text-sm font-medium text-gray-700">
                  {project.current_stage || '处理中...'}
                </span>
                <span className="text-sm font-medium text-gray-700">
                  {project.progress}%
                </span>
              </div>
              <div className="w-full bg-gray-200 rounded-full h-2">
                <div
                  className="bg-indigo-600 h-2 rounded-full transition-all duration-500"
                  style={{ width: `${project.progress}%` }}
                />
              </div>
            </div>
          )}

          {/* Content */}
          <div className="p-6">
            {/* 失败提示 */}
            {project.status === 'failed' && (
              <div className="bg-red-50 border border-red-200 rounded-lg p-4 mb-6">
                <p className="text-red-800 font-medium">生成失败</p>
                <p className="text-red-600 text-sm mt-1">
                  {project.error_message || '未知错误'}
                </p>
              </div>
            )}

            {/* 视频播放器 */}
            {project.status === 'completed' && project.output_video_path && (
              <div className="mb-6">
                <h2 className="text-xl font-semibold mb-4">生成的视频</h2>
                <video
                  controls
                  className="w-full rounded-lg shadow-md"
                  src={project.output_video_path}
                >
                  您的浏览器不支持视频播放
                </video>
                <div className="mt-4 flex gap-3">
                  <a
                    href={project.output_video_path}
                    download
                    className="flex items-center bg-indigo-600 text-white px-4 py-2 rounded-lg hover:bg-indigo-700 transition-colors"
                  >
                    <Download className="w-5 h-5 mr-2" />
                    下载视频
                  </a>
                </div>
              </div>
            )}

            {/* 脚本内容 */}
            {project.script && (
              <div>
                <h2 className="text-xl font-semibold mb-4">视频脚本</h2>
                <div className="space-y-4">
                  {project.script.scenes?.map((scene) => (
                    <div
                      key={scene.scene_id}
                      className="border border-gray-200 rounded-lg p-4"
                    >
                      <div className="flex items-center mb-2">
                        <span className="bg-indigo-100 text-indigo-800 text-xs font-medium px-2.5 py-0.5 rounded">
                          场景 {scene.scene_id}
                        </span>
                        <span className="ml-3 text-sm text-gray-500">
                          <Clock className="w-4 h-4 inline mr-1" />
                          {scene.duration} 秒
                        </span>
                      </div>
                      <p className="text-gray-700 mb-2">{scene.narration}</p>
                      <p className="text-sm text-gray-500 italic">
                        画面：{scene.visual_description}
                      </p>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* 处理中提示 */}
            {project.status !== 'completed' &&
              project.status !== 'failed' &&
              !project.script && (
                <div className="text-center py-12">
                  <Loader className="w-12 h-12 animate-spin mx-auto text-indigo-600 mb-4" />
                  <p className="text-gray-600">
                    AI 正在努力生成你的视频，请稍候...
                  </p>
                  <p className="text-sm text-gray-500 mt-2">
                    预计需要 5-10 分钟
                  </p>
                </div>
              )}
          </div>
        </div>
      </div>
    </div>
  )
}
