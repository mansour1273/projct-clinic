'use client'

import { useState, useEffect } from 'react'
import { useRouter } from 'next/navigation'
import { Card } from '@/components/ui/Card'
import { Button } from '@/components/ui/Button'
import { Users, UserPlus, Search, Eye, Edit } from 'lucide-react'

interface Patient {
  id: string
  national_id: string
  first_name: string
  last_name: string
  full_name: string
  phone: string
  insurance_base: string
  created_at: string
}

export default function PatientsList() {
  const router = useRouter()
  const [patients, setPatients] = useState<Patient[]>([])
  const [loading, setLoading] = useState(true)
  const [searchTerm, setSearchTerm] = useState('')

  useEffect(() => {
    fetchPatients()
  }, [])

  const fetchPatients = async () => {
    try {
      const response = await fetch('http://localhost:8000/api/patients/')
      if (response.ok) {
        const data = await response.json()
        setPatients(data.patients || [])
      }
    } catch (error) {
      console.error('Error fetching patients:', error)
    } finally {
      setLoading(false)
    }
  }

  const filteredPatients = patients.filter(patient =>
    patient.full_name.toLowerCase().includes(searchTerm.toLowerCase()) ||
    patient.national_id.includes(searchTerm)
  )

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-50 p-6">
        <div className="flex items-center justify-center h-64">
          <div className="text-lg text-gray-600">در حال بارگذاری...</div>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-gray-50 p-6">
      <div className="max-w-7xl mx-auto">
        {/* هدر */}
        <div className="mb-8">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <Users className="w-8 h-8 text-primary-600" />
              <div>
                <h1 className="text-3xl font-bold text-gray-900">مدیریت بیماران</h1>
                <p className="text-gray-600 mt-1">تعداد کل بیماران: {patients.length}</p>
              </div>
            </div>
            <Button
              onClick={() => router.push('/patients/new')}
              className="flex items-center gap-2"
            >
              <UserPlus className="w-4 h-4" />
              بیمار جدید
            </Button>
          </div>
        </div>

        {/* جستجو */}
        <Card className="mb-6">
          <div className="relative">
            <Search className="absolute right-3 top-1/2 transform -translate-y-1/2 text-gray-400 w-5 h-5" />
            <input
              type="text"
              placeholder="جستجو بر اساس نام یا کد ملی..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              className="w-full pr-10 pl-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-transparent"
            />
          </div>
        </Card>

        {/* لیست بیماران */}
        <Card>
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead>
                <tr className="border-b border-gray-200">
                  <th className="text-right py-4 px-6 font-semibold text-gray-900">کد ملی</th>
                  <th className="text-right py-4 px-6 font-semibold text-gray-900">نام کامل</th>
                  <th className="text-right py-4 px-6 font-semibold text-gray-900">تلفن</th>
                  <th className="text-right py-4 px-6 font-semibold text-gray-900">بیمه پایه</th>
                  <th className="text-right py-4 px-6 font-semibold text-gray-900">تاریخ ثبت</th>
                  <th className="text-right py-4 px-6 font-semibold text-gray-900">عملیات</th>
                </tr>
              </thead>
              <tbody>
                {filteredPatients.map((patient) => (
                  <tr key={patient.id} className="border-b border-gray-100 hover:bg-gray-50">
                    <td className="py-4 px-6 text-gray-900">{patient.national_id}</td>
                    <td className="py-4 px-6 text-gray-900">{patient.full_name}</td>
                    <td className="py-4 px-6 text-gray-900">{patient.phone || '-'}</td>
                    <td className="py-4 px-6 text-gray-900">{patient.insurance_base || '-'}</td>
                    <td className="py-4 px-6 text-gray-900">
                      {new Date(patient.created_at).toLocaleDateString('fa-IR')}
                    </td>
                    <td className="py-4 px-6">
                      <div className="flex gap-2">
                        <Button
                          variant="secondary"
                          size="sm"
                          onClick={() => router.push(`/patients/${patient.id}`)}
                          className="flex items-center gap-1"
                        >
                          <Eye className="w-4 h-4" />
                          مشاهده
                        </Button>
                        <Button
                          variant="secondary"
                          size="sm"
                          className="flex items-center gap-1"
                        >
                          <Edit className="w-4 h-4" />
                          ویرایش
                        </Button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>

            {filteredPatients.length === 0 && (
              <div className="text-center py-12 text-gray-500">
                هیچ بیمار یافت نشد
              </div>
            )}
          </div>
        </Card>
      </div>
    </div>
  )
}