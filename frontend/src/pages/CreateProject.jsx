import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useMutation } from '@tanstack/react-query'
import api from '../api/client'
import { ArrowLeft, Loader, Sparkles } from 'lucide-react'

export default function CreateProject() {
  const navigate = useNavigate()
  const [formData, setFormData] = useState({
    topic: '',
    style: 'educational',
    duration: 60,
    config: {
      image_style: 'realistic',
      voice_type: 'male',
      language: 'zh-CN',
    },
  })

  const createMutation = useMutation({
    mutationFn: async (data) => {
      const { data: response } = await api.post('/projects/', data)
      return response
    },
    onSuccess: (data) => {
      navigate(`/project/${data.id}`)
    },
  })

  const handleSubmit = (e) => {
    e.preventDefault()
    createMutation.mutate(formData)
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <div className="max-w-3xl mx-auto px-4 py-8">
        <button
          onClick={() => navigate('/')}
          className="flex items-center text-gray-600 hover:text-gray-800 mb-6"
        >
          <ArrowLeft className="w-5 h-5 mr-2" />
          返回
        </button>

        <div className="bg-white rounded-xl shadow-lg p-8">
          <div className="flex items-center mb-6">
            <Sparkles className="w-8 h-8 text-indigo-600 mr-3" />
            <h1 className="text-3xl font-bold text-gray-800">创建新视频</h1>
          </div>

          <form onSubmit={handleSubmit} className="space-y-6">
            {/* 主题 */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                视频主题 *
              </label>
              <input
                type="text"
                value={formData.topic}
                onChange={(e) =>
                  setFormData({ ...formData, topic: e.target.value })
                }
                placeholder="例如：如何在30天内学会Python编程"
                className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-transparent"
                required
              />
              <p className="text-sm text-gray-500 mt-1">
                描述你想要制作的视频内容，AI 会根据主题生成完整脚本
              </p>
            </div>

            {/* 风格 */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                视频风格 *
              </label>
              <select
                value={formData.style}
                onChange={(e) =>
                  setFormData({ ...formData, style: e.target.value })
                }
                className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-transparent"
              >
                <option value="educational">教育科普</option>
                <option value="entertainment">娱乐搞笑</option>
                <option value="marketing">营销推广</option>
                <option value="storytelling">故事叙述</option>
              </select>
            </div>

            {/* 时长 */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                视频时长 (秒)
              </label>
              <input
                type="number"
                value={formData.duration}
                onChange={(e) =>
                  setFormData({
                    ...formData,
                    duration: parseInt(e.target.value),
                  })
                }
                min="30"
                max="120"
                step="10"
                className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-transparent"
              />
              <p className="text-sm text-gray-500 mt-1">建议 30-120 秒</p>
            </div>

            {/* 图像风格 */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                图像风格
              </label>
              <select
                value={formData.config.image_style}
                onChange={(e) =>
                  setFormData({
                    ...formData,
                    config: { ...formData.config, image_style: e.target.value },
                  })
                }
                className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-transparent"
              >
                <option value="realistic">写实摄影</option>
                <option value="anime">动漫风格</option>
                <option value="cinematic">电影感</option>
                <option value="cartoon">卡通插画</option>
              </select>
            </div>

            {/* 配音类型 */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                配音声音
              </label>
              <select
                value={formData.config.voice_type}
                onChange={(e) =>
                  setFormData({
                    ...formData,
                    config: { ...formData.config, voice_type: e.target.value },
                  })
                }
                className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-transparent"
              >
                <option value="male">男声（云希）</option>
                <option value="female">女声（晓晓）</option>
                <option value="male_professional">专业男声</option>
                <option value="female_warm">温暖女声</option>
              </select>
            </div>

            {/* 提交按钮 */}
            <div className="pt-4">
              <button
                type="submit"
                disabled={createMutation.isPending}
                className="w-full bg-indigo-600 text-white py-3 px-6 rounded-lg hover:bg-indigo-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors font-medium flex items-center justify-center"
              >
                {createMutation.isPending ? (
                  <>
                    <Loader className="w-5 h-5 mr-2 animate-spin" />
                    创建中...
                  </>
                ) : (
                  <>
                    <Sparkles className="w-5 h-5 mr-2" />
                    开始生成视频
                  </>
                )}
              </button>
            </div>
          </form>

          <div className="mt-6 p-4 bg-blue-50 rounded-lg">
            <p className="text-sm text-blue-800">
              💡 <strong>提示</strong>：视频生成需要 5-10
              分钟，你可以先创建项目，然后在项目详情页查看实时进度。
            </p>
          </div>
        </div>
      </div>
    </div>
  )
}
