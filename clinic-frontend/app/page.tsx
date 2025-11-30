'use client'

import { useState } from 'react'
import { Card } from '@/components/ui/Card'
import { Button } from '@/components/ui/Button'
import { 
  Users, 
  Calendar, 
  FileText, 
  DollarSign,
  Activity,
  Stethoscope,
  UserPlus
} from 'lucide-react'

const stats = [
  {
    title: 'بیماران',
    value: '۱۲۴',
    icon: Users,
    color: 'text-blue-600',
    bgColor: 'bg-blue-50'
  },
  {
    title: 'نوبت امروز',
    value: '۸',
    icon: Calendar,
    color: 'text-green-600',
    bgColor: 'bg-green-50'
  },
  {
    title: 'ویزیت‌ها',
    value: '۴۵۶',
    icon: Activity,
    color: 'text-purple-600',
    bgColor: 'bg-purple-50'
  },
  {
    title: 'درآمد ماه',
    value: '۱۲,۵۰۰,۰۰۰',
    icon: DollarSign,
    color: 'text-yellow-600',
    bgColor: 'bg-yellow-50'
  }
]

const quickActions = [
  { 
    title: 'ثبت بیمار جدید', 
    icon: UserPlus, 
    onClick: () => window.location.href = '/patients/new' 
  },
  { 
    title: 'نوبت‌دهی', 
    icon: Calendar, 
    onClick: () => window.location.href = '/appointments/new' 
  },
  { 
    title: 'ثبت ویزیت', 
    icon: Stethoscope, 
    onClick: () => window.location.href = '/visits/new' 
  },
  { 
    title: 'صدور فاکتور', 
    icon: FileText, 
    onClick: () => window.location.href = '/invoices/new' 
  },
]

export default function Dashboard() {
  return (
    <div className="min-h-screen bg-gray-50 p-6">
      {/* هدر */}
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900">
          کلینیک فیزیوتراپی آریا
        </h1>
        <p className="text-gray-600 mt-2">خوش آمدید، دکتر پناهی</p>
      </div>

      {/* آمار */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
        {stats.map((stat, index) => (
          <Card key={index} className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-gray-600">{stat.title}</p>
                <p className="text-2xl font-bold text-gray-900 mt-1">
                  {stat.value}
                </p>
              </div>
              <div className={`p-3 rounded-full ${stat.bgColor}`}>
                <stat.icon className={`w-6 h-6 ${stat.color}`} />
              </div>
            </div>
          </Card>
        ))}
      </div>

      {/* اقدامات سریع */}
      <Card className="mb-8">
        <h2 className="text-xl font-bold text-gray-900 mb-6">اقدامات سریع</h2>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          {quickActions.map((action, index) => (
            <Button
              key={index}
              variant="secondary"
              className="flex flex-col items-center justify-center h-24 gap-3"
              onClick={action.onClick}
            >
              <action.icon className="w-8 h-8 text-primary-600" />
              <span className="text-sm font-medium">{action.title}</span>
            </Button>
          ))}
        </div>
      </Card>

      {/* نوبت‌های امروز */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        <Card>
          <h2 className="text-xl font-bold text-gray-900 mb-6">نوبت‌های امروز</h2>
          <div className="space-y-4">
            {[1, 2, 3].map((item) => (
              <div key={item} className="flex items-center justify-between p-4 bg-gray-50 rounded-lg">
                <div className="flex items-center gap-4">
                  <div className="w-10 h-10 bg-primary-100 rounded-full flex items-center justify-center">
                    <Users className="w-5 h-5 text-primary-600" />
                  </div>
                  <div>
                    <p className="font-medium text-gray-900">علی محمدی</p>
                    <p className="text-sm text-gray-600">فیزیوتراپی شانه</p>
                  </div>
                </div>
                <div className="text-left">
                  <p className="font-medium text-gray-900">۱۰:۳۰ صبح</p>
                  <p className="text-sm text-green-600">تأیید شده</p>
                </div>
              </div>
            ))}
          </div>
        </Card>

        {/* فعالیت‌های اخیر */}
        <Card>
          <h2 className="text-xl font-bold text-gray-900 mb-6">فعالیت‌های اخیر</h2>
          <div className="space-y-4">
            {[1, 2, 3].map((item) => (
              <div key={item} className="flex items-center gap-4 p-3 bg-gray-50 rounded-lg">
                <div className="w-8 h-8 bg-green-100 rounded-full flex items-center justify-center">
                  <Activity className="w-4 h-4 text-green-600" />
                </div>
                <div className="flex-1">
                  <p className="text-sm text-gray-900">ویزیت جدید ثبت شد</p>
                  <p className="text-xs text-gray-500">۵ دقیقه پیش</p>
                </div>
              </div>
            ))}
          </div>
        </Card>
      </div>
    </div>
  )
}