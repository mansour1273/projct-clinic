'use client'

import { useState, useEffect } from 'react'
import { useRouter } from 'next/navigation'
import { Card } from '@/components/ui/Card'
import { Button } from '@/components/ui/Button'
import { ArrowRight, UserPlus, Bug, Stethoscope } from 'lucide-react'

interface PatientFormData {
  national_id: string
  first_name: string
  last_name: string
  phone: string
  address: string
  doctor_id: string
  insurance_base_id: string
  insurance_supplementary_id: string
  supplementary_franchise: number
  tracking_code: string
  preferred_shift: string
  notes: string
}

interface Doctor {
  id: string
  first_name: string
  last_name: string
  full_name: string
  specialty: string
}

// سیستم لاگ‌گیری داخلی
class PatientDebugger {
  static logs: string[] = []

  static log(message: string, data?: any) {
    const timestamp = new Date().toLocaleTimeString('fa-IR')
    const logEntry = `${timestamp} - ${message}`
    this.logs.push(logEntry)
    
    console.group(`📝 ${message}`)
    console.log('⏰ زمان:', timestamp)
    if (data) console.log('📊 داده:', data)
    console.groupEnd()

    return logEntry
  }

  static async testBackendConnection() {
    this.log('شروع تست ارتباط با بک‌اند')
    
    const endpoints = [
      { name: 'ریشه', url: 'http://localhost:8000/' },
      { name: 'پزشکان', url: 'http://localhost:8000/api/doctors/' },
      { name: 'بیماران', url: 'http://localhost:8000/api/patients/' },
    ]

    for (const endpoint of endpoints) {
      try {
        this.log(`تست ${endpoint.name}...`)
        const response = await fetch(endpoint.url)
        const result = await response.text()
        
        if (response.ok) {
          this.log(`✅ ${endpoint.name} موفق`, JSON.parse(result))
        } else {
          this.log(`❌ ${endpoint.name} خطا: ${response.status}`, result)
        }
      } catch (error) {
        this.log(`🚫 ${endpoint.name} خطای شبکه`, error)
      }
    }
  }

  static clearLogs() {
    this.logs = []
  }

  static getLogs() {
    return this.logs
  }
}

export default function NewPatient() {
  const router = useRouter()
  const [loading, setLoading] = useState(false)
  const [debugLogs, setDebugLogs] = useState<string[]>([])
  const [doctors, setDoctors] = useState<Doctor[]>([])
  const [insuranceBases, setInsuranceBases] = useState<any[]>([])
  const [insuranceSupps, setInsuranceSupps] = useState<any[]>([])
  
  const [formData, setFormData] = useState<PatientFormData>({
    national_id: '',
    first_name: '',
    last_name: '',
    phone: '',
    address: '',
    doctor_id: '',
    insurance_base_id: '',
    insurance_supplementary_id: '',
    supplementary_franchise: 0,
    tracking_code: '',
    preferred_shift: 'صبح',
    notes: ''
  })

    useEffect(() => {
    const loadAll = async () => {
      await fetchDoctors()

      try {
        const bases = await (await fetch('http://localhost:8000/api/insurance/bases/')).json()
      const supps = await (await fetch('http://localhost:8000/api/insurance/supplementaries/')).json()

      setInsuranceBases(bases)
      setInsuranceSupps(supps)

      console.log('بیمه پایه:', bases)
      console.log('بیمه تکمیلی:', supps)
        if (bRes.ok) setInsuranceBases(await bRes.json())
        if (sRes.ok) setInsuranceSupps(await sRes.json())
      } catch (e) {}

      PatientDebugger.testBackendConnection().then(() => setDebugLogs(PatientDebugger.getLogs()))
    }
    loadAll()
  }, [])

  const fetchDoctors = async () => {
    PatientDebugger.log('دریافت لیست پزشکان از سرور')
    
    try {
      const response = await fetch('http://localhost:8000/api/doctors/')
      PatientDebugger.log(`پاسخ پزشکان - وضعیت: ${response.status}`)
      
      if (response.ok) {
        const data = await response.json()
        PatientDebugger.log(`✅ ${data.length} پزشک دریافت شد`, data)
        setDoctors(data)
      } else {
        const errorText = await response.text()
        PatientDebugger.log(`❌ خطای دریافت پزشکان: ${response.status}`, errorText)
        
        // داده‌های نمونه برای تست
        setDoctors([
          {
            id: "1",
            first_name: "ژیلا",
            last_name: "پناهی شاه‌نشین", 
            full_name: "ژیلا پناهی شاه‌نشین",
            specialty: "فیزیوتراپیست"
          },
          {
            id: "2", 
            first_name: "مهران",
            last_name: "اعظمی",
            full_name: "مهران اعظمی",
            specialty: "متخصص ارتوپدی"
          }
        ])
        PatientDebugger.log('📋 استفاده از داده‌های نمونه پزشکان')
      }
    } catch (error) {
      PatientDebugger.log('🚫 خطای شبکه در دریافت پزشکان', error)
      
      // داده‌های نمونه در صورت خطا
      setDoctors([
        {
          id: "1",
          first_name: "ژیلا",
          last_name: "پناهی شاه‌نشین", 
          full_name: "ژیلا پناهی شاه‌نشین",
          specialty: "فیزیوتراپیست"
        }
      ])
      PatientDebugger.log('📋 استفاده از داده‌های نمونه پزشکان به دلیل خطا')
    } finally {
      setDebugLogs(PatientDebugger.getLogs())
    }
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setLoading(true)
    
    PatientDebugger.log('شروع ثبت بیمار جدید')
    PatientDebugger.log('داده‌های فرم:', formData)

    try {
      PatientDebugger.log('ارسال درخواست به سرور...')
      
      const response = await fetch('http://localhost:8000/api/patients/', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(formData),
      })

      PatientDebugger.log(`پاسخ سرور - وضعیت: ${response.status}`)
      
      const responseText = await response.text()
      PatientDebugger.log('پاسخ خام سرور:', responseText)

      if (response.ok) {
        PatientDebugger.log('✅ بیمار با موفقیت ثبت شد')
        alert('بیمار با موفقیت ثبت شد')
        router.push('/patients')
      } else {
        let errorMessage = 'خطای ناشناخته'
        try {
          const errorData = JSON.parse(responseText)
          errorMessage = errorData.detail || errorData.message || responseText
        } catch {
          errorMessage = responseText
        }
        
        PatientDebugger.log(`❌ خطای سرور: ${errorMessage}`)
        alert(`خطا: ${errorMessage}`)
      }
    } catch (error) {
      PatientDebugger.log('🚫 خطای شبکه در ارسال درخواست', error)
      alert('خطا در ارتباط با سرور')
    } finally {
      setLoading(false)
      setDebugLogs(PatientDebugger.getLogs())
    }
  }

  const handleChange = (e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement | HTMLSelectElement>) => {
    const { name, value } = e.target
    setFormData(prev => ({
      ...prev,
      [name]: name === 'supplementary_franchise' ? parseFloat(value) || 0 : value
    }))
  }

  const runDebugTest = async () => {
    PatientDebugger.clearLogs()
    await PatientDebugger.testBackendConnection()
    setDebugLogs(PatientDebugger.getLogs())
  }

  return (
    <div className="min-h-screen bg-gray-50 p-6">
      <div className="max-w-6xl mx-auto">
        {/* هدر */}
        <div className="mb-8">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <UserPlus className="w-8 h-8 text-primary-600" />
              <div>
                <h1 className="text-3xl font-bold text-gray-900">ثبت بیمار جدید</h1>
                <p className="text-gray-600 mt-1">اطلاعات بیمار جدید را وارد کنید</p>
              </div>
            </div>
            <Button
              onClick={runDebugTest}
              variant="secondary"
              className="flex items-center gap-2"
            >
              <Bug className="w-4 h-4" />
              تست ارتباط
            </Button>
          </div>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* فرم اصلی */}
          <div className="lg:col-span-2">
            <Card>
              <form onSubmit={handleSubmit} className="space-y-6">
                {/* اطلاعات شخصی */}
                <div>
                  <h2 className="text-xl font-bold text-gray-900 mb-4">اطلاعات شخصی</h2>
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-2">
                        کد ملی *
                      </label>
                      <input
                        type="text"
                        name="national_id"
                        value={formData.national_id}
                        onChange={handleChange}
                        required
                        maxLength={10}
                        pattern="[0-9]{10}"
                        className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-transparent"
                        placeholder="۰۱۲۳۴۵۶۷۸۹"
                      />
                    </div>

                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-2">
                        نام *
                      </label>
                      <input
                        type="text"
                        name="first_name"
                        value={formData.first_name}
                        onChange={handleChange}
                        required
                        className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-transparent"
                        placeholder="نام بیمار"
                      />
                    </div>

                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-2">
                        نام خانوادگی *
                      </label>
                      <input
                        type="text"
                        name="last_name"
                        value={formData.last_name}
                        onChange={handleChange}
                        required
                        className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-transparent"
                        placeholder="نام خانوادگی بیمار"
                      />
                    </div>

                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-2">
                        تلفن
                      </label>
                      <input
                        type="tel"
                        name="phone"
                        value={formData.phone}
                        onChange={handleChange}
                        pattern="[0-9]{11}"
                        className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-transparent"
                        placeholder="۰۹۱۲۳۴۵۶۷۸۹"
                      />
                    </div>
                  </div>

                  <div className="mt-4">
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      آدرس
                    </label>
                    <textarea
                      name="address"
                      value={formData.address}
                      onChange={handleChange}
                      rows={3}
                      className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-transparent"
                      placeholder="آدرس کامل بیمار"
                    />
                  </div>
                </div>

                {/* پزشک معالج */}
                <div>
                  <h2 className="text-xl font-bold text-gray-900 mb-4">
                    <Stethoscope className="w-5 h-5 inline ml-2" />
                    پزشک معالج
                  </h2>
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-2">
                        پزشک *
                      </label>
                      <select
                        name="doctor_id"
                        value={formData.doctor_id}
                        onChange={handleChange}
                        required
                        className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-transparent"
                      >
                        <option value="">انتخاب پزشک</option>
                        {doctors.map((doctor) => {
                          const fullName = `${doctor.first_name} ${doctor.last_name}`.trim()
                          return (
                            <option key={doctor.id} value={doctor.id}>
                              {fullName} {doctor.specialty ? `- ${doctor.specialty}` : ''}
                            </option>
                        )
                      })}
                      </select>
                    </div>
                  </div>
                </div>

                {/* اطلاعات بیمه */}
                <div>
                  <h2 className="text-xl font-bold text-gray-900 mb-4">اطلاعات بیمه</h2>
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-2">
                        بیمه پایه
                      </label>
                                            <select
                        name="insurance_base_id"
                        value={formData.insurance_base_id}
                        onChange={handleChange}
                        className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-transparent"
                      >
                        <option value="">انتخاب بیمه پایه</option>
                        {insuranceBases.map((ins: any) => (
                          <option key={ins.id} value={ins.id}>
                            {ins.name} 
                          </option>
                        ))}
                      </select>
                    </div>

                   <div>
                      <label className="block text-sm font-medium text-gray-700 mb-2">
                        بیمه تکمیلی
                      </label>
                      <select
                        name="insurance_supplementary_id"
                        value={formData.insurance_supplementary_id}
                        onChange={handleChange}
                        className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-transparent"
                      >
                        <option value="">بدون بیمه تکمیلی</option>
                        {insuranceSupps.map((ins: any) => (
                          <option key={ins.id} value={ins.id}>
                            {ins.name} {ins.short_name && `(${ins.short_name})`}
                          </option>
                        ))}
                      </select>
                    </div>

                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-2">
                        درصد فرانشیز بیمار (اختیاری)
                      </label>
                      <input
                        type="number"
                        name="supplementary_franchise"
                        value={formData.supplementary_franchise}
                        onChange={handleChange}
                        min="0"
                        max="100"
                        step="0.01"
                        placeholder="مثلاً ۱۰"
                        className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-transparent"
                      />
                    </div>

                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-2">
                        کد رهگیری
                      </label>
                      <input
                        type="text"
                        name="tracking_code"
                        value={formData.tracking_code}
                        onChange={handleChange}
                        className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-transparent"
                        placeholder="کد رهگیری بیمه"
                      />
                    </div>
                  </div>
                </div>

                {/* تنظیمات */}
                <div>
                  <h2 className="text-xl font-bold text-gray-900 mb-4">تنظیمات</h2>
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-2">
                        شیفت ترجیحی
                      </label>
                      <select
                        name="preferred_shift"
                        value={formData.preferred_shift}
                        onChange={handleChange}
                        className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-transparent"
                      >
                        <option value="صبح">صبح</option>
                        <option value="بعدازظهر">بعدازظهر</option>
                      </select>
                    </div>
                  </div>

                  <div className="mt-4">
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      توضیحات
                    </label>
                    <textarea
                      name="notes"
                      value={formData.notes}
                      onChange={handleChange}
                      rows={3}
                      className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-transparent"
                      placeholder="توضیحات اضافی درباره بیمار"
                    />
                  </div>
                </div>

                {/* دکمه‌های اقدام */}
                <div className="flex gap-4 pt-6 border-t border-gray-200">
                  <Button
                    type="submit"
                    disabled={loading}
                    className="flex items-center gap-2"
                  >
                    {loading ? 'در حال ثبت...' : 'ثبت بیمار'}
                    <ArrowRight className="w-4 h-4" />
                  </Button>
                  
                  <Button
                    type="button"
                    variant="secondary"
                    onClick={() => router.push('/patients')}
                    disabled={loading}
                  >
                    انصراف
                  </Button>

                  <Button
                    type="button"
                    variant="secondary"
                    onClick={() => router.push('/debug')}
                    className="flex items-center gap-2"
                  >
                    <Bug className="w-4 h-4" />
                    صفحه دیباگ
                  </Button>
                </div>
              </form>
            </Card>
          </div>

          {/* پنل دیباگ */}
          <div className="lg:col-span-1">
            <Card>
              <h3 className="text-lg font-bold text-gray-900 mb-4 flex items-center gap-2">
                <Bug className="w-5 h-5" />
                لاگ دیباگ
              </h3>
              
              <div className="bg-gray-100 rounded-lg p-4 max-h-96 overflow-y-auto">
                {debugLogs.length === 0 ? (
                  <p className="text-gray-500 text-sm">هنوز فعالیتی ثبت نشده</p>
                ) : (
                  debugLogs.map((log, index) => (
                    <div key={index} className="text-xs font-mono mb-2 p-2 bg-white rounded border">
                      {log}
                    </div>
                  ))
                )}
              </div>

              <div className="mt-4 flex gap-2">
                <Button
                  size="sm"
                  variant="secondary"
                  onClick={runDebugTest}
                  className="flex-1"
                >
                  تست ارتباط
                </Button>
                <Button
                  size="sm"
                  variant="secondary"
                  onClick={() => {
                    PatientDebugger.clearLogs()
                    setDebugLogs([])
                  }}
                >
                  پاک کردن
                </Button>
              </div>
            </Card>
          </div>
        </div>
      </div>
    </div>
  )
}